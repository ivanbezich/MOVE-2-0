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
    limits: str = field(init=False, default=(
        "Advisory only. No tools, workspace use, writes, external calls, delegation or gate decisions."
    ))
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


@dataclass(frozen=True)
class Decision:
    mode: str | None
    allow: bool
    reasons: tuple[str, ...]


# Flat, coordinator-verified public references. Recognition and grant each name
# the exact scope below. The snapshot identifies the full effective inventory.
SCOPE = ("issuer", "policy", "origin", "destination", "harness", "session",
         "run", "mode", "snapshot")
INVENTORY = ("files", "context", "credentials", "connectors", "network", "writes")
REQUIRED = ("identity_verified", "fresh", "recognition_authorized", "grant_authorized",
            "advisory_only", "public_only", "activity_clean", "evidence_use")
EXCLUDED = ("revoked", "conversation", "answer_key", "future_change", "secrets",
            "private_data", "unrelated_domains", "live_writes")


def _utc(value):
    return type(value) is datetime and value.utcoffset() == timedelta(0)


def _ref(value):
    return type(value) is str and bool(value.strip())


def evaluate_eligibility(evidence, now_utc):
    """Check externally verified facts only. Never pass a reader's claims here."""
    return _evaluate(evidence, now_utc, local=False)


def _evaluate(evidence, now, *, local):
    e = evidence if type(evidence) is dict else {}
    errors = []
    mode = e.get("mode")
    if not _ref(mode) or mode not in ("strict", "trusted"):
        errors.append("unknown_mode")
    if e.get("source") != "verified_harness":
        errors.append("unverified_source")
    for key in (*SCOPE, "recognition", "grant", "freshness", "revocation_check"):
        if not _ref(e.get(key)):
            errors.append("missing_" + key)
    scope = tuple(e.get(k) for k in SCOPE)
    for key in ("recognition_scope", "grant_scope"):
        if type(e.get(key)) is not tuple or e[key] != scope:
            errors.append(key)
    if e.get("recognizing_domain") != e.get("destination"):
        errors.append("destination_recognition")
    for key in REQUIRED:
        if e.get(key) is not True:
            errors.append(key)
    for key in EXCLUDED:
        if e.get(key) is not False:
            errors.append(key)
    for key in ("tools", "workspace", "write_capability"):
        if type(e.get(key)) is not bool or (mode == "strict" and e[key]):
            errors.append(key)
    if mode == "trusted":
        for key in (*INVENTORY, "risk_acceptance", "monitoring"):
            if not _ref(e.get(key)):
                errors.append("missing_" + key)
        if e.get("accepted_snapshot") != e.get("snapshot") or e.get("authority_accepted") is not True:
            errors.append("exposure_unapproved")
        for key in ("inventory_complete", "boundary_enforced", "activity_complete"):
            if e.get(key) is not True:
                errors.append(key)
    # The coordinator supplies independent validity windows. A captured reply
    # outlives reader duty only while recognition, access and local use hold.
    for window in ("snapshot", "recognition", "use", "grant"):
        start, end = e.get(window + "_start"), e.get(window + "_end")
        if not (all(map(_utc, (start, end, now))) and start < end and start <= now
                and (now < end or (local and window == "grant"))):
            errors.append(window + "_window")
    return Decision(mode if _ref(mode) else None, not errors, tuple(errors))


class Exchange:
    """One immutable selection and two requests. No launch or I/O.

    Verify the environment before launch and supply actual session evidence
    here before delivery. Re-supply current facts at every point of use.
    """
    def __init__(self, evidence, now):
        decision = evaluate_eligibility(evidence, now)
        if not decision.allow:
            raise ValueError(decision.reasons)
        self._selected = evidence.copy()
        self._last = now
        self._requests = ()
        self._dispatch = None
        self._returned = {}
        self.revoked = False

    def check(self, evidence, now, *, local=False):
        decision = _evaluate(evidence, now, local=local)
        if ((decision.reasons and decision.reasons != ("grant_window",))
                or evidence != self._selected or not _utc(now) or now < self._last):
            self.revoked = True
        if self.revoked:
            return False
        self._last = now
        return local or (decision.allow and len(self._returned) < 2 and
                         (self._dispatch is None or now - self._dispatch < timedelta(minutes=5)))

    def dispatch(self, a, b, evidence, now):
        """Authorize exactly one joint delivery. The caller delivers manually."""
        if not self.check(evidence, now) or self._dispatch is not None:
            return False
        if ((a.case.arm, b.case.arm) != ("A", "B") or a.case.request == b.case.request
                or a.case.topic == b.case.topic or evidence["destination"] != "move-common"
                or evidence["origin"] != "move-common"
                or any(x.case.run != evidence["run"] or x.sender != evidence["session"]
                       for x in (a, b))):
            return False
        self._dispatch = now
        self._requests = (a, b)
        return True

    def permits(self, state, evidence, now, *, local):
        return self.check(evidence, now, local=local) and state.binding in self._requests

    def capture(self, binding, reference, answer):
        self._returned.setdefault(binding.key, {}).setdefault(reference, answer)


@dataclass
class State:
    """One request. Close intake at timeout or after authorized replay."""
    binding: Binding
    exchange: Exchange
    tick: int = 10
    premise: int = 1
    revoked: bool = False
    closed: bool = False

    @property
    def evidence(self):
        return self.exchange._returned


def review(state, evidence, now):
    """Recompute at presentation time. Historical text stays separate from status."""
    case = state.binding.case
    if (not state.exchange.permits(state, evidence, now, local=True)
            or state.revoked or state.tick >= case.grant_expiry):
        return "unauthorized"
    records = state.evidence.get(state.binding.key, {})
    if not records:
        return "unresolved"
    if len(records) > 1:
        return "conflict"
    if state.premise != case.premise or state.tick >= case.deadline:
        return "stale"
    return "current"


def reconcile(state, envelope, sender, evidence, now, *, replay=False):
    """Return (status, evidence reference). Rejections never reserve a key."""
    binding = state.binding
    case = binding.case
    if (not state.exchange.permits(state, evidence, now, local=replay is True)
            or (replay and not state.evidence.get(binding.key))
            or type(sender) is not str or sender != binding.sender or state.closed
            or review(state, evidence, now) == "unauthorized"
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
    state.exchange.capture(binding, reference, Answer(**{k: envelope[k] for k in fields}))
    return review(state, evidence, now), reference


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
