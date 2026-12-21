"""Local Mission Control writer lock and roll-forward recovery for two-file commits."""
import hashlib
import json
import os
import re
import time
from contextlib import contextmanager
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl


@contextmanager
def workspace_lock(root: Path, *, writer=False):
    state = root / "continuity" / ".mc-local"
    state.mkdir(parents=True, exist_ok=True)
    # Keep the lock file stable. Closing the descriptor releases the OS lock,
    # including on process exit. Windows supports locking beyond EOF.
    with (state / "lock").open("a+b") as handle:
        handle.seek(0)
        if os.name == "nt":
            # LK_LOCK waits a whole second on every collision.
            deadline = time.monotonic() + 10
            while True:
                try:
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except PermissionError:
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.01)
        else:
            fcntl.flock(handle, fcntl.LOCK_EX)
        if (state / "pending.json").exists():
            if not writer:
                raise RuntimeError("Pending Mission Control transition. Retry the interrupted command first.")
            _finish(state)
        yield state


def _stage(path: Path, data: bytes):
    with path.open("wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def replace_bytes(state: Path, dest: Path, data: bytes):
    temp = state / "publishing.tmp"
    _stage(temp, data)
    os.replace(temp, dest)


def _digest(data: bytes):
    return hashlib.sha256(data).hexdigest()


def _current(path: Path):
    return _digest(path.read_bytes()) if path.exists() else None


def commit_transition(state: Path, item: Path, data: bytes, event: dict):
    """Under workspace_lock, stage both files before publishing the commit intent."""
    ledger = state.parent / "events.jsonl"
    history = ledger.read_bytes() if ledger.exists() else b""
    if history and not history.endswith(b"\n"):
        history += b"\n"
    history += (json.dumps(event, separators=(",", ":")) + "\n").encode()
    intent = {"item": item.name}
    for key, target, content in (("item_file", item, data), ("ledger", ledger, history)):
        _stage(state / key, content)
        intent[key] = [_current(target), _digest(content)]
    replace_bytes(state, state / "pending.json", json.dumps(intent).encode())
    _finish(state)


def _finish(state: Path):
    # A crash can leave either target already published. Never overwrite an
    # unrelated manual edit or a different checkout during recovery.
    pending = state / "pending.json"
    intent = json.loads(pending.read_bytes())
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.yaml", intent["item"]):
        raise ValueError("Invalid pending item name")
    item = state.parent / "items" / intent["item"]
    moves = []
    for key, target in (("item_file", item), ("ledger", state.parent / "events.jsonl")):
        old, new = intent[key]
        current = _current(target)
        if current == new:
            continue
        if current != old or _current(state / key) != new:
            raise RuntimeError(f"Recovery conflict at {target}. Preserve pending files for review.")
        moves.append((state / key, target))
    for staged, target in moves:
        os.replace(staged, target)
    pending.unlink()
