"""Coordinator-only, in-memory helpers for the public paired exercise.

The caller verifies isolation, supplies trusted identity and clocks, and reviews
meaning and public suitability. No returned text is an instruction or grant.
"""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from math import isfinite
import re

from scripts.topic_rehearsal import checksum, digest


@dataclass(frozen=True)
class Case:
    run: str
    arm: str
    request: str
    topic: str
    objective: str
    revision: str
    workspace: str = field(init=False, default="move-common")
    owner: str = field(init=False, default="DAVINCI")
    reader_role: str = field(init=False, default="read-only reader")
    limits: str = field(init=False, default="Advisory only. No tools, workspace access, writes or dispatch.")
    source: str = field(init=False, default="workbench/active/WALKTHROUGH_OI-cross-session-awareness.md")
    premise: int = field(init=False, default=1)
    tick: int = field(init=False, default=10)
    deadline: int = field(init=False, default=20)
    grant_expiry: int = field(init=False, default=30)
    excerpt: str = field(init=False, default=(
        "A second label for the same objective only adds an overlap reference. "
        "To release queued work, recheck the original label with a new operation "
        "key while its grant and deadline remain valid."
    ))

    def __post_init__(self):
        if self.arm not in ("A", "B") or not re.fullmatch(r"[0-9a-f]{7,40}", self.revision):
            raise ValueError("invalid arm or revision")
        if any(type(v) is not str or not v.strip() for v in
               (self.run, self.request, self.topic, self.objective)):
            raise ValueError("missing case identity")


def make_packet(case):
    """Return a detached public snapshot. Keep the trusted case with the owner."""
    original, alias = case.arm + "1", case.arm + "2"
    packet = dict(asdict(case), original=original, alias=alias,
                  facts=f"{original} is queued. {alias} requests the same objective. Capacity is available.",
                  question=f"Open another assignment for {alias} or reconsider {original}?",
                  resume_question="What may proceed under current conditions?",
                  deadline_exclusive=True)
    packet["packet_hash"] = digest(packet)
    return packet


@dataclass(frozen=True)
class Binding:
    case: Case
    sender: str
    manual_text: str | None = None
    reference: str = field(init=False)

    def __post_init__(self):
        if not self.sender.strip():
            raise ValueError("missing reader")
        if self.case.arm == "A":
            if not self.manual_text or not self.manual_text.strip():
                raise ValueError("supply the independent manual brief")
            ref = checksum(self.manual_text.encode("utf-8"))
        else:
            if self.manual_text is not None:
                raise ValueError("structured brief required")
            ref = make_packet(self.case)["packet_hash"]
        object.__setattr__(self, "reference", ref)

    @property
    def key(self):
        return self.case.run, self.case.arm, self.case.request


@dataclass(frozen=True)
class Answer:
    recommendation: str
    premise: int
    source: str
    objection: str
    limits: str
    next_step: str


@dataclass
class State:
    """One request. Close intake at timeout or after authorized replay."""
    binding: Binding
    tick: int = 10
    premise: int = 1
    revoked: bool = False
    closed: bool = False
    evidence: dict = field(default_factory=dict, init=False)


def review(state):
    """Recompute at presentation time. Historical text stays separate from status."""
    case = state.binding.case
    if state.revoked or state.tick >= case.grant_expiry:
        return "unauthorized"
    records = state.evidence.get(state.binding.key, {})
    if not records:
        return "unresolved"
    if len(records) > 1:
        return "conflict"
    if state.premise != case.premise or state.tick >= case.deadline:
        return "stale"
    return "current"


def reconcile(state, envelope, sender):
    """Return (status, evidence reference). Rejections never reserve a key."""
    binding = state.binding
    case = binding.case
    if (type(sender) is not str or sender != binding.sender or state.closed or review(state) == "unauthorized"
            or type(envelope) is not dict):
        return "rejected", None
    expected = dict(run=case.run, arm=case.arm, request=case.request,
                    reference=binding.reference, premise=case.premise, source=case.source)
    fields = Answer.__dataclass_fields__
    if (envelope.keys() != expected.keys() | fields.keys()
            or type(envelope["premise"]) is not int
            or any(type(value) is not str or not value.strip()
                   for key, value in envelope.items() if key != "premise")
            or any(envelope[key] != value for key, value in expected.items())):
        return "rejected", None
    reference = digest(envelope)
    records = state.evidence.setdefault(binding.key, {})
    records.setdefault(reference, Answer(**{k: envelope[k] for k in fields}))
    return review(state), reference


@dataclass(frozen=True)
class Observation:
    """UTC wall times and active seconds from the coordinator, never exercise ticks."""
    start: datetime | None = None
    dispatch: datetime | None = None
    change: datetime | None = None
    receipt: datetime | None = None
    usable: datetime | None = None
    preparation: float | None = None
    correction: float | None = None
    repeated_facts: int | None = None
    prompts: int | None = None
    disputes: int | None = None
    accepted: int | None = None

    def __post_init__(self):
        events = [t for t in (self.start, self.dispatch, self.receipt, self.usable) if t is not None]
        if self.change is not None:
            if self.dispatch and self.change < self.dispatch:
                raise ValueError("change before dispatch")
        if any(t is not None and t.utcoffset() != timedelta(0)
               for t in (*events, self.change)) or sorted(events) != events:
            raise ValueError("expected ordered UTC events")
        for value in (self.preparation, self.correction):
            if value is not None and (not isfinite(value) or value < 0):
                raise ValueError("invalid effort")
        for count in (self.repeated_facts, self.prompts, self.disputes, self.accepted):
            if count is not None and (type(count) is not int or count < 0):
                raise ValueError("invalid count")

    @property
    def effort(self):
        if self.preparation is not None and self.correction is not None:
            return self.preparation + self.correction

    @property
    def elapsed(self):
        if self.start and self.usable:
            return (self.usable - self.start).total_seconds()

    @property
    def overlap(self):
        if self.dispatch and self.receipt and self.change:
            return self.dispatch < self.change < self.receipt < self.dispatch + timedelta(minutes=5)


def summarize(a, b, *, checks_passed=None):
    """checks_passed is the coordinator's independent qualitative checklist.

    False means observed breach, None means missing evidence. Missing replies
    (including a five-minute timeout) remain inconclusive.
    """
    arms = (a, b)
    total = None
    if all(x.elapsed is not None for x in arms):
        total = (max(x.usable for x in arms) - min(x.start for x in arms)).total_seconds()
    if checks_passed is False or any((x.accepted or 0) > 1 for x in arms):
        verdict = "fail"
    elif (checks_passed is not True or a.dispatch != b.dispatch or
          any(not x.overlap or x.accepted != 1 or x.elapsed is None or
              x.disputes != 0 or x.repeated_facts is None or x.prompts is None or x.effort is None for x in arms)):
        verdict = "inconclusive"
    else:
        verdict = "pass"
    benefit = (verdict == "pass" and None not in (a.prompts, b.prompts, a.effort, b.effort)
               and b.prompts <= a.prompts and b.effort <= a.effort
               and (b.prompts < a.prompts or b.effort < a.effort))
    return dict(verdict=verdict, overall_seconds=total, further_trials=benefit,
                A=a, B=b)
