"""Local pickup evidence. Never interpret receipt prose as an execution grant."""
import hashlib
import json
from pathlib import Path

import yaml

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def _yaml_load(raw: str | bytes) -> object:
    return yaml.load(raw, Loader=_YAML_LOADER)


ALLOWED_RECEIPT_DIRS = ("continuity/receipts", "workbench/inbox", "workbench/outputs")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def local_bytes(root, ref, allowed):
    path = (root / ref).resolve()
    if not any(path.is_relative_to(root / directory) for directory in allowed):
        return None
    if path.suffix.lower() != ".md" or not path.is_file():
        return None
    return path.read_bytes()


def receipt_gap(data, item_id):
    if data is None:
        return "Missing or outside the allowed local receipt locations."
    try:
        text = data.decode("utf-8-sig").replace("\r\n", "\n")
        if not text.startswith("---\n") or "\n---\n" not in text[4:] + "\n":
            return "No readable front matter. Check for staged or escaped text."
        fields = _yaml_load((text[4:] + "\n").split("\n---\n", 1)[0])
    except (UnicodeError, yaml.YAMLError):
        return "Unreadable receipt metadata."
    if not isinstance(fields, dict):
        return "Receipt does not identify this item."
    closed_items = fields.get("closed_items")
    matches_item = fields.get("task_id") == item_id or (
        isinstance(closed_items, list) and item_id in closed_items
    )
    if not matches_item:
        return "Receipt does not identify this item."
    if fields.get("status") != "CLOSED":
        return "Receipt does not record final closure."
    return None


def normalize_receipt_ref(root: Path, ref: str) -> str | None:
    """Return a repo-relative POSIX path if ref is inside ALLOWED_RECEIPT_DIRS, else None."""
    if not isinstance(ref, str) or not ref.strip():
        return None
    root = root.resolve()
    raw = ref.strip().replace("\\", "/")
    path = (Path(raw) if Path(raw).is_absolute() else root / raw).resolve()
    if not any(path.is_relative_to(root / directory) for directory in ALLOWED_RECEIPT_DIRS):
        return None
    return path.relative_to(root).as_posix()


def validate_receipt_ref(root: Path, ref: str | None, item_id: str, *, allow_absolute: bool = False) -> tuple[str | None, str | None]:
    """Validate a work-item receipt_ref and return (normalized_posix_ref, error_message)."""
    if not isinstance(ref, str) or not ref.strip():
        return None, "Missing receipt_ref."
    raw = ref.strip().replace("\\", "/")
    if not allow_absolute and (Path(raw).is_absolute() or (len(raw) >= 2 and raw[1] == ":")):
        return None, f"receipt_ref must be workspace-relative (got absolute path '{ref}')."
    root = root.resolve()
    normalized = normalize_receipt_ref(root, raw)
    if normalized is None:
        allowed_str = ", ".join(ALLOWED_RECEIPT_DIRS)
        return None, f"Missing or outside the allowed local receipt locations ({allowed_str})."
    data = local_bytes(root, normalized, ALLOWED_RECEIPT_DIRS)
    gap = receipt_gap(data, item_id)
    if gap:
        return normalized, gap
    return normalized, None


def pickup_inputs(root: Path, state, items, events):
    """Capture only digests and diagnostic categories for the derived snapshot."""
    root = root.resolve()
    index_path = root / "continuity/pickup.yaml"
    raw = index_path.read_bytes() if index_path.is_file() else b""
    index = _yaml_load(raw) or {}
    if not isinstance(index, dict) or not isinstance(index.get("sources", {}), dict):
        raise ValueError("Invalid pickup index")
    versions = {"index": digest(raw), "state": digest(json.dumps(
        state, sort_keys=True, default=str, ensure_ascii=False).encode())}
    decisions = {}
    for entry in state.get("approved_decisions", []):
        key = entry["id"]
        if key in decisions:
            raise ValueError(f"Ambiguous decision ID: {key}")
        decisions[key] = digest(json.dumps(entry, sort_keys=True, default=str).encode())
    versions["decisions"] = decisions
    issues = {}
    sources = {}
    for key, ref in index.get("sources", {}).items():
        if not isinstance(ref, str) or Path(ref).is_absolute():
            raise ValueError("Expected workspace-relative pickup reference")
        content = local_bytes(root, ref, ("workbench/active", "workbench/outputs", "governance"))
        sources[key] = digest(content) if content is not None else None
    versions["sources"] = sources
    receipts = {}
    latest = {event["item_id"]: event["new_state"] for event in events}
    conflicts = set(latest)
    for item in items:
        key = item["item_id"]
        if all(item.get(k) == v for k, v in latest.get(key, {}).items()):
            conflicts.discard(key)
        ref = item.get("receipt_ref")
        if not ref:
            if item.get("lane") == "done":
                issues[key] = "No linked receipt. Check the decision record."
            continue
        content = local_bytes(root, ref, ALLOWED_RECEIPT_DIRS)
        receipts[key] = digest(content) if content is not None else None
        if item.get("lane") == "done":
            gap = receipt_gap(content, key)
            if gap:
                issues[key] = gap
    versions["receipts"] = receipts
    return {"versions": versions, "closure_gaps": issues, "ledger_conflicts": sorted(conflicts)}, index


def saved_compiled_at(root: Path) -> str | None:
    cached = root / "continuity/views/mission-control-snapshot.json"
    try:
        saved = json.loads(cached.read_bytes())
    except (OSError, ValueError):
        return None
    if isinstance(saved, dict) and isinstance(saved.get("compiled_at"), str):
        return saved["compiled_at"]
    return None


def differences(saved, fresh):
    # A copied hash does not establish that cached rows or flags are correct.
    return sorted(key for key in fresh if key != "compiled_at" and saved.get(key) != fresh[key])


def report(root, snapshot, state, index, topic):
    cached = root / "continuity/views/mission-control-snapshot.json"
    try:
        saved = json.loads(cached.read_bytes())
    except (OSError, ValueError):
        saved = {}
    changed = differences(saved if isinstance(saved, dict) else {}, snapshot)
    info = snapshot["pickup"]
    print(f"MOVE pickup | {root.resolve()} | {snapshot['anchored_sha']} | local sources only")
    if isinstance(index.get("session_count"), int) and not isinstance(index.get("session_count"), bool):
        last_sid = index.get("latest_session") or f"S-{index['session_count']:03d}"
        last_h = index.get("last_harness")
        by_str = f" by {last_h}" if isinstance(last_h, str) and last_h.strip() else ""
        print(f"Session: {last_sid} (last closed{by_str}) | Next: S-{index['session_count'] + 1:03d}")
    if changed:
        print("STALE or missing saved view. Changed fields: " + ", ".join(changed))
        if isinstance(saved, dict) and saved.get("pickup"):
            before = saved["pickup"]["versions"]
            for group in ("decisions", "receipts", "sources"):
                old, new = before.get(group, {}), info["versions"][group]
                keys = [k for k in old.keys() | new.keys() if old.get(k) != new.get(k)]
                if keys:
                    print(f"Recheck {group}: " + ", ".join(sorted(keys)))
        print("Use current sources below. Recompile before relying on the saved view.")
    else:
        print("Saved snapshot matches local inputs.")
    print(f"Technical checkpoint (separate from conversation): {state.get('as_of_checkpoint')} | gate: {state.get('gate_status')}")
    print(f"Open flags: {len(snapshot['needs_ivan_queue'])} (review leads, not approval requests)")
    q_sum = snapshot.get("quarantine_summary") or {}
    if q_sum.get("pending_audit_count", 0) > 0:
        pending_list = ", ".join(q_sum.get("pending_sessions") or [])
        print(f"Quarantine: {q_sum['pending_audit_count']} pending_audit ({pending_list})")
        if q_sum.get("advisory"):
            print(f"ADVISORY: {q_sum['advisory']}")
    for item in snapshot["items"]:
        if item.get("gate_status") == "HALTED" or item["lane"] == "blocked":
            print(f"HOLD {item['item_id']}: {item['lane']} / {item['gate_status']}")
    for lease in snapshot.get("active_leases", []):
        extra = []
        if lease.get("stream_id"):
            extra.append(f"stream={lease['stream_id']}")
        if lease.get("branch"):
            extra.append(f"branch={lease['branch']}")
        suffix = (" " + " ".join(extra)) if extra else ""
        print(
            f"LEASE {lease.get('item_id')}: session={lease.get('session_id')} "
            f"harness={lease.get('harness')} role={lease.get('actor_role')} "
            f"until={lease.get('expires_at')}{suffix}"
        )
    streams = index.get("streams")
    if isinstance(streams, dict):
        for sid, info_s in sorted(streams.items()):
            if not isinstance(info_s, dict):
                continue
            branch_str = f" branch={info_s['branch']}" if info_s.get("branch") else ""
            print(
                f"STREAM {sid}: status={info_s.get('status', 'unknown')} "
                f"session={info_s.get('latest_session', '?')} "
                f"key={info_s.get('current', '?')}{branch_str}"
            )
    for key, gap in info["closure_gaps"].items():
        print(f"{key}: closure recorded, evidence incomplete. {gap} Verify before relying on the outcome.")
    blockers = [f"Ledger disagrees with item: {key}" for key in info["ledger_conflicts"]]
    for hold in index.get("holds", []):
        print("HOLD " + hold)
    if not index.get("return_point") or not index.get("supersedes"):
        blockers.append("Incomplete return point or supersession record.")
    sources = index.get("sources", {})
    selected = topic or index.get("current")
    if index.get("current") not in sources or not selected or selected not in sources:
        blockers.append("Missing or unknown pickup reference. Check continuity/pickup.yaml.")
    for key, value in info["versions"]["sources"].items():
        if value is None:
            blockers.append(f"Missing or out-of-scope source: {key}")
    if not state.get("as_of_checkpoint") or not state.get("gate_status"):
        blockers.append("Incomplete continuity/current-state.yaml")
    if blockers:
        for message in blockers:
            print("HOLD " + message)
        return 2
    print(f"Conversation: {index['current']} | continuity/pickup.yaml")
    print(f"Read first: {sources[selected]}")
    print("Supersedes:", index["supersedes"])
    print("Scope:", index.get("scope", selected))
    due = index.get("decisions_due")
    if due is None:
        print("Decisions due for this conversation: unknown. Check the current handoff.")
    elif isinstance(due, list) and all(isinstance(q, str) and q.strip() for q in due):
        print("Decisions due for this conversation:", " | ".join(due) or "none recorded")
    else:
        raise ValueError("Expected a list of current decision questions")
    print("Reconcile against the handoff. Do not import unrelated backlog or gate decisions.")
    if selected != index["current"]:
        print(f"Shared checkpoint: {sources[index['current']]}")
    for entry in state.get("approved_decisions", []):
        if entry["id"].split("-")[0] == selected:
            print(f"{entry['id']}: {entry['summary']}")
    print("Technical permissions constrain action. They do not select the next conversation. No permissions transfer.")
    print("Return point:", index["return_point"])
    return 1 if changed else 0
