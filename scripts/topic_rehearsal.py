"""Offline, synthetic Mission Control rehearsal. No live adapters or user input."""
from __future__ import annotations

import contextlib
import hashlib
import json
import re
import sqlite3
import tempfile
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


class Refused(Exception):
    """Caller-visible failure deliberately contains no record metadata."""


def require(ok):
    if not ok:
        raise Refused("unavailable")


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def label(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value))
    return value


@dataclass(frozen=True)
class Grant:
    actor: str
    topic: str
    actions: frozenset
    until: int = 600
    workspace: str = "demo"
    audience: str = "exercise"
    limit: int = 1


QUESTION = "Can a session resume after an access change?"
# Closed vocabulary: fictional observations are data, never commands or free text.
FINDINGS = {
    "cache": ("Restore the earlier view", "cached-summary", "Freshness uncertain"),
    "access": ("Expired source permission prevents restoration", "expiry-check",
               "Disputes restoring the earlier view"),
    "audit": ("Check the handoff separately", "coverage", "Coverage incomplete"),
}
OBJECTIVES = {"continuity": "cache", "permission": "access", "followup": "audit"}
EPOCH = datetime(2026, 12, 13, 12, tzinfo=timezone.utc)
# Fixture policy: one slot per participant, staggered so topics can overlap.
# Never derive this calendar from confirmed topics, visibility or current load.
WINDOW_SECONDS = 20


def scoped_id(topic, local):
    """Unique journal key. Local references always travel with their topic."""
    return encode(["demo", label(topic), label(local)])


class Rehearsal:
    """A trusted fixture driver owns the clock, permissions and one private journal.

    Only the driver calls these methods. Actor bindings come from the fixture,
    never from participant content. A restart reopens a connection, not the driver.
    """

    def __init__(self, blind=False):
        self.t, self.owner, self.a, self.b, self.link = (
            ("Cedar", "Robin", "Lark", "Finch", "Delta") if blind
            else ("T1", "O", "A", "B", "H1"))
        self.now = self.floor = 0
        self.grants = {}
        self.revoked = set()
        self.scratch = {}
        self.diagnostics = Counter()
        self.head = None
        self.tmp = tempfile.TemporaryDirectory(prefix="move-rehearsal-")
        self.root = Path(self.tmp.name).resolve()
        self.path = self.root / "fixture.sqlite"
        self.path.touch(exist_ok=False)
        self.identity = self._identity()
        self.db = self._connect()
        self.db.executescript("""
            CREATE TABLE events(
                seq INTEGER PRIMARY KEY, op TEXT UNIQUE NOT NULL, fingerprint TEXT NOT NULL,
                kind TEXT NOT NULL, actor TEXT NOT NULL, target TEXT NOT NULL,
                moment INTEGER NOT NULL, result TEXT NOT NULL, changes TEXT NOT NULL);
            CREATE TABLE returns(
                id TEXT PRIMARY KEY, seq INTEGER UNIQUE REFERENCES events(seq));
            PRAGMA user_version=1;
        """)
        self.head = self._head()
        self.calendar = (self.t, "Second", "Third")
        for t in self.calendar:
            self.allow("Principal", t, "confirm appoint transfer merge rotate read disclose")
            self.allow(self.owner, t, "read edit dispatch resolve disclose")
            self.allow("Reader", t, "read")
            for person in (self.a, self.b):
                self.allow(person, t, "receive submit")
        self.allow("Deputy", self.t, "read duty")
        self.allow("NewOwner", self.t, "read resolve edit dispatch")
        self.allow(self.b, self.t, "source", until=5, key="source")
        self.checks = [("public", "fresh", 0)]

    def allow(self, actor, topic, actions, until=600, key=None, **kw):
        self.grants[key or f"{actor}-{topic}"] = Grant(
            actor, topic, frozenset(actions.split()), until, **kw)

    def permits(self, actor, topic, action, key=None):
        k = key or f"{actor}-{topic}"
        g = self.grants.get(k)
        return bool(g and k not in self.revoked and g.actor == actor and g.topic == topic
                    and g.workspace == "demo" and g.audience == "exercise"
                    and action in g.actions and self.floor <= self.now < g.until)

    def advance(self, seconds):
        require(type(seconds) is int and seconds >= 0 and self.now >= self.floor)
        self.now += seconds
        self.floor = self.now

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.db.close()
        self.head = None
        self.tmp.cleanup()

    def _identity(self):
        p = self.path
        require(p == self.root / "fixture.sqlite" and p.is_file()
                and not self.root.is_symlink() and not p.is_symlink()
                and p.resolve() == p and p.stat().st_nlink == 1)
        stat = p.stat()
        return stat.st_dev, stat.st_ino

    def _connect(self):
        db = sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True,
                             timeout=0, isolation_level=None)
        db.execute("PRAGMA foreign_keys=ON")
        require(db.execute("PRAGMA foreign_keys").fetchone() == (1,))
        return db

    def _head(self):
        rows = self.db.execute("SELECT * FROM events ORDER BY seq").fetchall()
        ids = self.db.execute("SELECT * FROM returns ORDER BY id").fetchall()
        schema = self.db.execute("SELECT name,sql FROM sqlite_master ORDER BY name").fetchall()
        return len(rows), digest([schema, rows, ids])

    def _verify(self):
        require(self.head is not None and self._identity() == self.identity
                and self.floor <= self.now and self.db.execute(
                    "PRAGMA user_version").fetchone() == (1,) and self._head() == self.head)
        self.floor = self.now

    def reconnect(self):
        self.db.close()
        try:
            require(self._identity() == self.identity and self.head is not None)
            self.db = self._connect()
            require(self.db.execute("PRAGMA integrity_check").fetchall() == [("ok",)])
            self._verify()
        except (OSError, sqlite3.Error, Refused):
            self.head = None
            self.db.close()
            raise Refused("unavailable") from None

    @contextlib.contextmanager
    def _transaction(self, write=False):
        require(self.head is not None)
        try:
            self.db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            try:
                self._verify()
            except Refused:
                self.head = None
                raise
            yield
            new_head = self._head() if write else self.head
            self.db.commit()
            self.head = new_head
        except (sqlite3.Error, OSError) as error:
            self.db.rollback()
            if getattr(error, "sqlite_errorcode", None) == sqlite3.SQLITE_BUSY:
                raise Refused("busy") from None
            self.head = None
            raise Refused("unavailable") from None
        except BaseException:
            self.db.rollback()
            raise

    def _state(self):
        state = {}
        for (delta,) in self.db.execute("SELECT changes FROM events ORDER BY seq"):
            state.update(json.loads(delta))
        return state

    def capture(self, cues, harvest=False, complete=True):
        for origin, purpose in cues:
            label(origin)
            require(purpose in (self.t, "Second", "Third"))
            entry = self.scratch.setdefault(purpose, dict(
                origins=[], disposition="pending", source="HARVEST" if harvest else "dialogue"))
            if origin not in entry["origins"]:
                entry["origins"].append(origin)
        return [k for k, v in self.scratch.items() if v["disposition"] == "pending"], complete

    def disposition(self, actor, topic, value):
        require(actor == "Principal" and self.permits(actor, topic, "confirm")
                and value in ("deferred", "rejected", "pending", "ambiguous")
                and topic in self.scratch and self.scratch[topic]["disposition"] != "confirmed")
        self.scratch[topic]["disposition"] = value

    def apply(self, actor, op, action, topic, **args):
        """Trusted driver operation; strict named arguments, no paths or commands."""
        try:
            with self._transaction(write=True):
                operation = scoped_id(topic, op)
                require(self.permits(actor, topic, action))
                if action != "submit" and action != "confirm":
                    require(self.permits(actor, topic, "read"))
                if action == "confirm":
                    require(actor == "Principal" and self.permits(actor, topic, "appoint"))
                handlers = {"confirm": self._confirm, "dispatch": self._dispatch,
                            "submit": self._submit, "edit": self._edit,
                            "rotate": self._rotate, "resolve": self._resolve,
                            "transfer": self._transfer, "merge": self._merge}
                require(action in handlers)
                fp = digest([actor, topic, action, args])
                seen = self.db.execute(
                    "SELECT fingerprint,result FROM events WHERE op=?", (operation,)).fetchone()
                if seen:
                    require(seen[0] == fp)
                    if action == "confirm":
                        require(all(self.permits(actor, k, permission)
                                    for k in args["named"] for permission in ("confirm", "appoint")))
                    elif action == "merge":
                        require(self.permits(actor, args["other"], "read"))
                    elif action in ("resolve", "edit", "dispatch"):
                        require(self._state()[topic]["owner"] == actor)
                    return seen[1]
                state = self._state()
                before = {k: encode(v) for k, v in state.items()}
                if action != "confirm":
                    require(topic in state and state[topic]["status"] == "open")
                result = handlers[action](state, actor, topic, **args)
                changed = {k: v for k, v in state.items() if before.get(k) != encode(v)}
                require(changed)
                cur = self.db.execute(
                    "INSERT INTO events(op,fingerprint,kind,actor,target,moment,result,changes)"
                    " VALUES(?,?,?,?,?,?,?,?)",
                    (operation, fp, action, actor, topic, self.now, result, encode(changed)))
                if action == "submit":
                    return_id = scoped_id(topic, result)
                    require(not self.db.execute("SELECT 1 FROM returns WHERE id=?",
                                                (return_id,)).fetchone())
                    self.db.execute("INSERT INTO returns VALUES(?,?)", (return_id, cur.lastrowid))
            if action == "confirm":
                for k in changed:
                    self.scratch[k]["disposition"] = "confirmed"
            return result
        except (KeyError, TypeError, ValueError, Refused) as error:
            self.diagnostics["refusals"] += 1
            if isinstance(error, Refused):
                raise
            raise Refused("unavailable") from None

    def _confirm(self, state, actor, topic, *, named):
        require(isinstance(named, dict) and topic in named)
        for k, owner in named.items():
            require(k not in state and self.scratch[k]["disposition"] == "pending"
                    and self.permits(actor, k, "confirm") and self.permits(actor, k, "appoint")
                    and self.permits(owner, k, "resolve"))
            state[k] = dict(id=k, workspace="demo", owner=owner, rev=1, status="open",
                            question={self.t: QUESTION, "Second": "How is duty rotated?",
                                      "Third": "What can be deferred?"}[k],
                            origins=self.scratch[k]["origins"], audience="exercise",
                            confirmation=actor, appointment=f"{actor}-{k}", jobs={}, findings={},
                            constraint="Original access", decision=None, history=[],
                            links=[self.link] if k == self.t else [], duty=None)
        return topic

    def _check(self, t, expected):
        require(type(expected) is int and t["rev"] == expected)

    def _rotate(self, state, actor, topic, *, deputy, expiry):
        require(self.permits(deputy, topic, "duty") and self.now < expiry)
        state[topic]["duty"] = [deputy, expiry]
        return topic

    def _transfer(self, state, actor, topic, *, expected, previous, successor):
        t = state[topic]
        self._check(t, expected)
        require(t["owner"] == previous and self.permits(successor, topic, "resolve")
                and self.permits(actor, topic, "appoint"))
        t["owner"] = successor
        t["rev"] += 1
        return topic

    def _slot_end(self, topic, participant):
        """Return the exclusive deadline or None, independent of other journals."""
        offset = 0 if participant == self.a else WINDOW_SECONDS // 2
        window, elapsed = divmod(self.now + offset, WINDOW_SECONDS)
        if self.calendar[window % len(self.calendar)] == topic:
            return self.now + WINDOW_SECONDS - elapsed
        return None

    def _dispatch(self, state, actor, topic, *, expected, job, objective, participant,
                  ttl=60, dependency=None, cancel=False):
        t = state[topic]
        self._check(t, expected)
        require(t["owner"] == actor and objective in OBJECTIVES and type(ttl) is int
                and ttl > 0 and type(cancel) is bool)
        jobs = t["jobs"]
        label(job)
        require(participant in (self.a, self.b))
        if dependency is not None:
            require(dependency in jobs and dependency != job)
        old = jobs.get(job)
        if old:
            require(old["status"] in ("queued", "open") and old["objective"] == objective
                    and old["actor"] == participant and old["dependency"] == dependency)
            if cancel or self.now >= old["expiry"]:
                old["status"] = "cancelled" if cancel else "expired"
                old["reserved"] = 0
                old["ended"] = self.now
                return job
            require(old["status"] == "queued")
        else:
            # Keys and overlap aliases share one immutable namespace per topic.
            # Only an identical operation replay may reuse an alias.
            require(not cancel and all(job not in j["overlap"] for j in jobs.values()))
            for j, other in jobs.items():
                if (other["objective"] == objective and other["status"] in ("open", "queued")
                        and other["expiry"] > self.now):
                    other["overlap"].append(job)
                    return j
        grant = f"{participant}-{topic}"
        # A reservation cannot outlive its slot, even with a longer requested TTL.
        # Non-borrowing keeps views, retries and packet availability isolated.
        slot_end = self._slot_end(topic, participant)
        occupied = any(j["actor"] == participant and j["status"] == "open"
                       and j["expiry"] > self.now for j in jobs.values())
        reason = None
        if not all(self.permits(participant, topic, a, grant) for a in ("receive", "submit")):
            reason = "mandate"
        elif dependency and jobs[dependency]["status"] != "completed":
            reason = "dependency"
        elif slot_end is None or occupied or self.grants[grant].limit < 1:
            reason = "capacity"
        if old:
            require(reason is None or old["reason"] != reason)
        expiry = old["expiry"] if old else self.now + ttl
        if reason is None:
            expiry = min(expiry, slot_end, self.grants[grant].until)
        jobs[job] = dict(actor=participant, base=t["rev"], objective=objective, grant=grant,
                         expiry=expiry, dependency=dependency,
                         destination=topic, status="queued" if reason else "open", reason=reason,
                         requested=old["requested"] if old else self.now,
                         mandate=f"{actor}-{topic}", reserved=0 if reason else 1,
                         issued=None if reason else self.now, overlap=old["overlap"] if old else [])
        return job

    def _submit(self, state, actor, topic, *, job, base, finding, rid):
        t = state[topic]
        j = t["jobs"][job]
        require(j["actor"] == actor and j["destination"] == topic
                and self.permits(actor, topic, "submit", j["grant"])
                and self.permits(t["owner"], topic, "dispatch", j["mandate"])
                and j["status"] == "open" and j["expiry"] > self.now
                and type(base) is int and base == j["base"]
                and OBJECTIVES[j["objective"]] == finding)
        label(rid)
        j.update(status="completed", ended=self.now, reserved=0)
        t["findings"][rid] = dict(actor=actor, job=job, base=base, evidence=FINDINGS[finding],
                                  stale=base != t["rev"], reviewed=False)
        return rid

    def _edit(self, state, actor, topic, *, expected, change):
        t = state[topic]
        self._check(t, expected)
        require(t["owner"] == actor)
        if change == "expired":
            require(not self.permits(self.b, topic, "source", "source"))
            require(t["constraint"] == "Original access")
            t["constraint"] = "Source permission expired"
            t["decision"] = None
            for f in t["findings"].values():
                f["stale"] = True
        elif change == "initiative":
            require("Initiative" not in t["links"])
            t["links"].append("Initiative")
        else:
            require(change == "close" and not self._pending(t))
            t["status"] = "closed"
        t["rev"] += 1
        return topic

    def _pending(self, t):
        return (any(j["status"] in ("open", "queued") and j["expiry"] > self.now
                    for j in t["jobs"].values())
                or any(not f["reviewed"] for f in t["findings"].values()))

    def _resolve(self, state, actor, topic, *, expected, reviewed, outcome):
        t = state[topic]
        self._check(t, expected)
        require(actor == t["owner"] and outcome in ("summary", "disputed")
                and isinstance(reviewed, list) and reviewed and len(set(reviewed)) == len(reviewed))
        for rid in reviewed:
            f = t["findings"][rid]
            require(not f["reviewed"])
            f["reviewed"] = True
        t["decision"] = dict(base=expected, reviewed=sorted(reviewed), actor=actor,
                             affected=sorted(set(t["links"])),
                             outcome=outcome, reason=t["constraint"],
                             next="Review handoff" if outcome == "summary" else "Await owner decision")
        t["history"].append(t["decision"])
        t["rev"] += 1
        return topic

    def _merge(self, state, actor, topic, *, expected, other, other_rev, owner):
        a, b = state[topic], state[other]
        self._check(a, expected)
        self._check(b, other_rev)
        require(actor == "Principal" and self.permits(actor, other, "merge")
                and self.permits(actor, other, "read")
                and all(self.permits(actor, k, "appoint") for k in (topic, other))
                and owner in (a["owner"], b["owner"]) and self.permits(owner, topic, "resolve")
                and topic != other and b["status"] == "open" and a["audience"] == b["audience"]
                and not self._pending(a) and not self._pending(b))
        b.update(status="merged", successor=topic, rationale="Principal consolidated related purposes")
        a.setdefault("predecessors", []).append(other)
        a["owner"] = owner
        for t in (a, b):
            t["rev"] += 1
        return topic

    def packet(self, actor, topic, job):
        with self._transaction():
            require(self.permits(actor, topic, "receive"))
            t = self._state().get(topic)
            require(t and job in t["jobs"])
            j = t["jobs"][job]
            require(j["actor"] == actor and j["status"] == "open" and j["expiry"] > self.now
                    and self.permits(t["owner"], topic, "dispatch", j["mandate"])
                    and self.permits(actor, topic, "submit", j["grant"]))
            return dict(job=job, topic=topic, question=t["question"], base=j["base"],
                        objective=j["objective"], evidence=OBJECTIVES[j["objective"]],
                        expiry=j["expiry"], destination=j["destination"])

    def view(self, actor, topic):
        with self._transaction():
            require(self.permits(actor, topic, "read"))
            t = self._state().get(topic)
            require(t)
            if actor == "Deputy":
                require(t["duty"] and t["duty"][0] == actor and t["duty"][1] > self.now
                        and self.permits(actor, topic, "duty"))
            fields = ("id", "question", "owner", "rev", "constraint", "status")
            result = {k: t[k] for k in fields}
            decision = t["decision"]
            result["outcome"] = decision["outcome"] if decision else "pending"
            result["next"] = decision["next"] if decision else "Await review"
            result["affected"] = sorted(set(t["links"]))
            result["impact_review"] = decision["affected"] if decision else []
            result["review_pending"] = any(not f["reviewed"] for f in t["findings"].values())
            result["positions"] = [
                f["actor"] + " — " + f["evidence"][0] + (" (stale)" if f["stale"] else "")
                for f in t["findings"].values() if f["reviewed"]]
            if actor == t["owner"] or actor == "Principal":
                for j in t["jobs"].values():
                    if j["status"] in ("open", "queued") and j["expiry"] <= self.now:
                        j.update(status="expired", reserved=0, ended=j["expiry"])
                successor = t.get("successor")
                result.update(jobs=t["jobs"], findings=t["findings"], history=t["history"],
                              origins=t["origins"])
                if successor and self.permits(actor, successor, "read"):
                    result.update(successor=successor, rationale=t["rationale"])
                predecessors = [k for k in t.get("predecessors", [])
                                if self.permits(actor, k, "read")]
                if predecessors:
                    result["predecessors"] = predecessors
            return result

    def inbox(self, actor, checks):
        self.view(actor, self.t)
        # A fictional source may exist outside the audience. Filter before counting.
        visible = [c for c in checks if c[0] == "public" or
                   (c[0] == "source" and self.permits(actor, self.t, "source", "source"))]
        if not visible or all(c[1] == "unavailable" for c in visible):
            status = "unavailable"
        elif any(c[1] not in ("fresh", "stale") for c in visible):
            status = "partial"
        elif any(c[1] == "stale" for c in visible):
            status = "stale"
        elif any(type(c[2]) is not int or c[2] < 0 for c in visible):
            status = "partial"
        elif any(c[2] for c in visible):
            status = "pending"
        else:
            status = "verified empty"
        return status, self.now, len(visible)

    def summary(self, actor):
        v = self.view(actor, self.t)
        require(actor == "Reader" and v["outcome"] == "summary" and v["rev"] == 3
                and self.link in v["impact_review"] and len(v["positions"]) == 2
                and not v["review_pending"] and v["constraint"] == "Source permission expired")
        coverage, _, _ = self.inbox(actor, self.checks)
        stamp = (EPOCH + timedelta(seconds=self.now)).isoformat()
        build = checksum(Path(__file__).read_bytes())
        # A visible correlation ID cannot depend on excluded journal records.
        return (f"# Fictional handoff · {self.t}\n\n"
                f"Audience: exercise reader · Run: {self.t}-{digest(v)[:12]} · "
                f"Revision: {v['rev']} · As of {stamp} (simulated UTC)\n\n"
                f"Build SHA-256: {build}\n\n"
                f"Coverage: two reviewed public contributions and direct handoffs only. "
                f"Scoped inbox: {coverage}.\n\n"
                f"**{v['question']}** Accountable owner: {v['owner']}.\n\n"
                + "\n".join("- " + line for line in v["positions"])
                + f"\n\n{v['constraint']}. Current decision: use the safe summary only. "
                "Restoring the earlier view was proposed and remains unauthorized.\n\n"
                f"Next permitted action: review {self.link} using the safe summary.\n").encode()


def deliver(packet, expected, actor):
    require(actor == "Reader" and checksum(packet) == expected
            and b"Audience: exercise reader " in packet)
    return packet


def exercise(blind=False, restricted=False):
    with Rehearsal(blind) as r:
        t, owner = r.t, r.owner
        r.capture([("first", t), ("repeat", t), ("other", "Second")])
        r.capture([("missed", "Third")], harvest=True)
        r.disposition("Principal", "Second", "rejected")
        r.disposition("Principal", "Third", "deferred")
        r.apply("Principal", "approve", "confirm", t, named={t: owner})

        def send(job, objective, participant):
            return r.apply(owner, "request-" + job, "dispatch", t, expected=1,
                           job=job, objective=objective, participant=participant)
        send("j1", "continuity", r.a)
        send("j2", "permission", r.b)
        require(send("j3", "continuity", r.a) == "j1")
        send("j4", "followup", r.a)
        a, b = r.packet(r.a, t, "j1"), r.packet(r.b, t, "j2")
        r.apply("Principal", "duty", "rotate", t, deputy="Deputy", expiry=20)
        r.advance(5)
        r.apply(owner, "change", "edit", t, expected=1, change="expired")
        for p, person in [(a, r.a), (b, r.b), (a, r.a)]:
            r.apply(person, "reply-" + p["job"], "submit", t, job=p["job"],
                    base=p["base"], rid="R" + p["job"], finding=p["evidence"])
        r.apply(owner, "cancel", "dispatch", t, expected=2, job="j4",
                objective="followup", participant=r.a, cancel=True)
        r.apply(owner, "decision", "resolve", t, expected=2,
                reviewed=["Rj1", "Rj2"], outcome="summary")
        r.reconnect()
        if restricted:
            r.checks.append(("source", "fresh", 123))
        job = r.view(owner, t)["jobs"]["j4"]
        require(job["ended"] - job["requested"] == 5)
        packet = r.summary("Reader")
        return deliver(packet, checksum(packet), "Reader")


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true", help="Use alternate fictional labels")
    sys.stdout.buffer.write(exercise(parser.parse_args().blind))
