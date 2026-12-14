"""Coordinator-only, transient onboarding for one exercise run.

The coordinator independently authenticates each authority, checks the actual
session and attests current facts at the injected UTC instant. References are
opaque public identifiers, never credentials. These checks cannot authenticate
input. Never deserialize reader messages into evidence or operations. Review
the reply separately and keep only a permitted public summary outside this API.
"""
from dataclasses import asdict, dataclass, fields, is_dataclass, replace
from datetime import datetime, timedelta

from scripts.topic_handoff_pilot import SCOPE, evaluate_eligibility


@dataclass(frozen=True)
class Proof:
    source: str
    reference: str
    simulated: bool
    checked_at: datetime


@dataclass(frozen=True)
class Window:
    start: datetime
    end: datetime

    def current(self, now):
        return self.start <= now < self.end


@dataclass(frozen=True)
class Identity:
    origin: str
    issuer: str
    participant: str


@dataclass(frozen=True)
class Enrollment:
    proof: Proof
    identity: Identity
    display_name: str
    validity: Window
    active: bool


@dataclass(frozen=True)
class Binding:
    identity: Identity
    harness: str
    session: str


@dataclass(frozen=True)
class Scope:
    binding: Binding
    destination: str
    policy: str  # revision-qualified policy reference
    role: str
    purpose: str
    owner: str
    run: str
    mode: str
    snapshot: str


@dataclass(frozen=True)
class Policy:
    """Destination recognition derived for this session under scope.policy."""
    proof: Proof
    scope: Scope
    recognizing_domain: str
    validity: Window
    recognition_authorized: bool
    accepted_snapshot: str | None
    risk_acceptance: str | None
    authority_accepted: bool | None


@dataclass(frozen=True)
class Access:
    freshness: str
    identity_verified: bool
    fresh: bool
    tools: bool
    workspace: bool
    write_capability: bool
    conversation: bool
    answer_key: bool
    future_change: bool
    secrets: bool
    private_data: bool
    unrelated_domains: bool
    live_writes: bool
    files: str
    context: str
    credentials: str
    connectors: str
    network: str
    writes: str
    inventory_complete: bool
    boundary_enforced: bool
    monitoring: str | None
    activity_complete: bool | None
    activity_clean: bool


@dataclass(frozen=True)
class Session:
    proof: Proof
    scope: Scope
    validity: Window
    access: Access


@dataclass(frozen=True)
class Permission:
    proof: Proof
    scope: Scope
    validity: Window
    evidence_use: bool


@dataclass(frozen=True)
class Evidence:
    enrollment: Enrollment
    origin_proof: Proof
    origin_binding: Binding
    session: Session
    recognition: Policy
    use: Permission


@dataclass(frozen=True)
class Grant:
    """A mandate for one public advisory reply without tools or delegation."""
    proof: Proof
    grant_id: str
    scope: Scope
    validity: Window
    mandate: str
    mandate_validity: Window
    grant_authorized: bool
    advisory_only: bool
    public_only: bool
    revocation_check: str
    revoked: bool


@dataclass(frozen=True)
class Result:
    outcome: str
    reasons: tuple[str, ...]
    authority: str
    next_step: str


def _deny(authority, *reasons):
    return Result("denied", reasons, authority, {
        "origin": "Verify current issuance and session binding.",
        "destination": "Obtain current recognition, exposure and use decisions.",
        "harness": "Verify a fresh session and its effective access.",
        "delegator": "Check the mandate and issue a new scoped grant.",
        "DAVINCI": "Withhold action and check the clock and assignment.",
    }[authority])


def _valid(value, expected):
    # Equality alone would accept e.g. 0 in place of False.
    if expected in (str | None, bool | None):
        return value is None or _valid(value, str if expected == str | None else bool)
    if type(value) is not expected:
        return False
    if expected is str:
        return bool(value) and value == value.strip() and value.isprintable()
    if expected is datetime:
        return value.utcoffset() == timedelta(0)
    if is_dataclass(expected):
        return all(_valid(getattr(value, f.name), f.type) for f in fields(expected))
    return expected is bool


def _project(scope):
    return {**asdict(scope), **asdict(scope.binding), **asdict(scope.binding.identity)}


def _eligibility(e, grant, now):
    session, policy = e.session, e.recognition
    facts = {k: v for k, v in _project(session.scope).items() if k in SCOPE}
    facts.update(asdict(session.access), source=session.proof.source,
                 recognizing_domain=policy.recognizing_domain,
                 recognition=policy.proof.reference,
                 recognition_authorized=policy.recognition_authorized,
                 risk_acceptance=policy.risk_acceptance,
                 accepted_snapshot=policy.accepted_snapshot,
                 authority_accepted=policy.authority_accepted,
                 grant=grant.grant_id, grant_authorized=grant.grant_authorized,
                 advisory_only=grant.advisory_only, public_only=grant.public_only,
                 revoked=grant.revoked, revocation_check=grant.revocation_check,
                 evidence_use=e.use.evidence_use)
    for name, record in (("recognition", policy), ("grant", grant)):
        source = _project(record.scope)
        facts[name + "_scope"] = tuple(source[key] for key in SCOPE)
    for name, record in (("snapshot", session), ("recognition", policy),
                         ("grant", grant), ("use", e.use)):
        facts[name + "_start"] = record.validity.start
        facts[name + "_end"] = record.validity.end
    return evaluate_eligibility(facts, now)


def _stable(record):
    """Pin underlying records, allowing a new verification instant."""
    return replace(record, proof=replace(record.proof, checked_at=None))


class Onboarding:
    """Use a fresh coordinator-issued run ID after restart. One grant per session."""

    def __init__(self, run, *, simulated=False):
        if not _valid(run, str) or type(simulated) is not bool:
            raise ValueError("invalid exercise configuration")
        self._run = run
        self._simulated = simulated
        self._last = None
        self._enrolled = {}
        self._connections = {}
        self._seen = set()
        self._grants = {}
        self._ended = {}
        self._participant = None
        self._harness = None
        self._retired = set()

    def _clock(self, now):
        if not _valid(now, datetime) or (self._last and now < self._last):
            return _deny("DAVINCI", "invalid_clock")
        self._last = now

    def _verified(self, proof, source, now):
        return (proof.source == "verified_" + source and proof.checked_at == now
                and proof.simulated == self._simulated)

    def _origin(self, record, now):
        if not _valid(record, Enrollment) or not self._verified(record.proof, "origin", now):
            return _deny("origin", "unverified_issuance")
        key = record.identity
        if not self._simulated and key.origin != "move-common":
            return _deny("origin", "outside_exercise")
        if not record.active and record.validity.current(now):
            self._retired.add(key)
        if key in self._retired or not record.active or not record.validity.current(now):
            if key in self._enrolled:
                del self._enrolled[key]
                for sid, evidence in list(self._connections.items()):
                    if evidence.enrollment.identity == key:
                        self._end(sid, "retired")
            return _deny("origin", "inactive_identity")
        if key in self._enrolled and self._enrolled[key] != _stable(record):
            return _deny("origin", "conflicting_issuance")

    def enroll(self, record, now):
        if error := self._clock(now) or self._origin(record, now):
            return error
        if not self._simulated and self._participant not in (None, record.identity):
            return _deny("origin", "different_participant")
        self._participant = record.identity
        self._enrolled[record.identity] = _stable(record)
        return Result("enrolled", (), "origin", "Verify a new session.")

    def _check(self, e, now):
        if type(e) is not Evidence:
            return _deny("DAVINCI", "missing_evidence")
        if error := self._origin(e.enrollment, now):
            return error
        if (e.enrollment.identity not in self._enrolled
                or not _valid(e.origin_proof, Proof)
                or not self._verified(e.origin_proof, "origin", now)
                or not _valid(e.origin_binding, Binding)
                or e.origin_binding.identity != e.enrollment.identity):
            return _deny("origin", "missing_binding_or_enrollment")
        s, p, use = e.session, e.recognition, e.use
        if (not _valid(s, Session) or not self._verified(s.proof, "harness", now)
                or s.scope.binding != e.origin_binding or not s.validity.current(now)):
            return _deny("harness", "session_evidence")
        scope, a = s.scope, s.access
        if (scope.run != self._run or scope.role != "advisory"
                or scope.mode not in ("strict", "trusted")
                or (not self._simulated and scope.destination != "move-common")):
            return _deny("DAVINCI", "outside_exercise")
        if (not _valid(p, Policy) or not self._verified(p.proof, "destination", now)
                or p.scope != scope or p.recognizing_domain != scope.destination
                or not p.validity.current(now) or not p.recognition_authorized):
            return _deny("destination", "recognition")
        if (not _valid(use, Permission) or not self._verified(use.proof, "destination", now)
                or use.scope != scope or not use.validity.current(now) or not use.evidence_use):
            return _deny("destination", "evidence_use")
        if not (a.identity_verified and a.fresh and a.inventory_complete
                and a.boundary_enforced and a.activity_clean):
            return _deny("harness", "incomplete_or_unclean_access")
        if any((a.conversation, a.answer_key, a.future_change, a.secrets,
                a.private_data, a.unrelated_domains, a.live_writes)):
            return _deny("harness", "excluded_access")
        if scope.mode == "strict" and (a.tools or a.workspace or a.write_capability):
            return _deny("harness", "strict_access")
        if scope.mode == "trusted":
            if not p.authority_accepted or not p.risk_acceptance or p.accepted_snapshot != scope.snapshot:
                return _deny("destination", "exposure_unapproved")
            if not a.activity_complete or not a.monitoring:
                return _deny("harness", "activity_incomplete")

    def _demonstration_allowed(self, scope):
        return (scope.owner == "DAVINCI" and scope.purpose == "workshop"
                and self._harness in (None, scope.binding.harness)
                and not self._connections and len(self._seen) < 2
                and (not self._seen or "consumed" in self._ended.values()))

    def connect(self, evidence, now):
        if error := self._clock(now) or self._check(evidence, now):
            return error
        sid = evidence.origin_binding.session
        if sid in self._seen:
            return _deny("harness", "session_replay")
        scope = evidence.session.scope
        if not self._simulated:
            if not self._demonstration_allowed(scope):
                return _deny("DAVINCI", "outside_demonstration")
        self._harness = scope.binding.harness
        self._seen.add(sid)
        self._connections[sid] = evidence
        return Result("connected", (), "delegator", "Verify a one-reply grant.")

    def _end(self, sid, reason):
        self._connections.pop(sid, None)
        if grant := self._grants.pop(sid, None):
            self._ended[grant.grant_id] = reason

    def _review(self, sid, e, grant, now):
        original = self._connections[sid]
        if (type(e) is not Evidence or type(e.enrollment) is not Enrollment
                or e.enrollment.identity != original.enrollment.identity):
            return _deny("origin", "subject_mismatch")
        if error := self._check(e, now):
            return error
        if (e.origin_binding != original.origin_binding
                or e.origin_proof.reference != original.origin_proof.reference):
            return _deny("origin", "binding_drift")
        if _stable(e.session) != _stable(original.session):
            return _deny("harness", "session_drift")
        if (_stable(e.recognition) != _stable(original.recognition)
                or _stable(e.use) != _stable(original.use)):
            return _deny("destination", "decision_drift")
        if (not _valid(grant, Grant) or not self._verified(grant.proof, "delegator", now)
                or grant.scope != e.session.scope):
            return _deny("delegator", "grant_scope_or_source")
        if sid in self._grants and _stable(grant) != _stable(self._grants[sid]):
            return _deny("delegator", "grant_drift")
        window = grant.validity
        if (not grant.mandate_validity.current(now)
                or window.start < max(original.session.proof.checked_at, grant.mandate_validity.start)
                or window.end - window.start > timedelta(minutes=5)
                or window.end > min(grant.mandate_validity.end, e.enrollment.validity.end,
                                    e.session.validity.end, e.recognition.validity.end,
                                    e.use.validity.end)):
            return _deny("delegator", "grant_bounds")
        decision = _eligibility(e, grant, now)
        if not decision.allow:
            return _deny("delegator", *decision.reasons)

    def authorize(self, sid, evidence, grant, now):
        if error := self._clock(now):
            return error
        if not _valid(sid, str) or sid not in self._connections or sid in self._grants:
            return _deny("DAVINCI", "session_unavailable")
        if _valid(grant, Grant) and (grant.grant_id in self._ended or any(
                g.grant_id == grant.grant_id for g in self._grants.values())):
            return _deny("delegator", "grant_replay")
        if error := self._review(sid, evidence, grant, now):
            self._end(sid, "denied")
            return error
        self._grants[sid] = grant
        step = ("Close unused without dispatch." if not self._simulated and len(self._seen) == 2
                else "Allow at most one public advisory reply.")
        return Result("authorized", (), "DAVINCI", step)

    def accept_return(self, sid, evidence, grant, sender, now):
        """Sender is independently verified transport metadata, never reply text."""
        if error := self._clock(now):
            return error
        if not _valid(sid, str) or sid not in self._grants:
            return _deny("DAVINCI", "no_active_grant")
        if not self._simulated and len(self._seen) == 2:
            self._end(sid, "unexpected_return")
            return _deny("DAVINCI", "unused_grant_only")
        if not _valid(sender, Binding) or sender != self._connections[sid].origin_binding:
            return _deny("harness", "sender_mismatch")
        if error := self._review(sid, evidence, grant, now):
            self._end(sid, "revoked")
            return error
        self._end(sid, "consumed")
        return Result("accepted", (), "DAVINCI", "Keep only the permitted public summary.")

    def close(self, sid, now):
        if error := self._clock(now):
            return error
        if not _valid(sid, str) or sid not in self._seen:
            return _deny("DAVINCI", "unknown_session")
        self._end(sid, "closed")
        return Result("closed", (), "DAVINCI", "Require a new session and grant.")
