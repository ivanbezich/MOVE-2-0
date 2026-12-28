"""Local Mission Control writer lock and roll-forward recovery for two-file commits."""
import hashlib
import json
import os
import re
import secrets
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl


def resolve_common_root(root: Path) -> Path:
    """Resolve the shared main checkout root when running inside a linked git worktree."""
    resolved = root.resolve()
    git_marker = resolved / ".git"
    if not git_marker.exists():
        return resolved
    # Linked worktrees have a .git file (not directory) pointing to the common gitdir.
    if git_marker.is_dir():
        return resolved
    res = subprocess.run(
        ["git", "-C", str(resolved), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        return resolved
    common_git = Path(res.stdout.strip()).resolve()
    if common_git.name == ".git" and common_git.parent.is_dir():
        return common_git.parent
    return resolved


def shared_leases_dir(root: Path) -> Path:
    """Return the shared continuity/leases directory across all linked worktrees."""
    return resolve_common_root(root) / "continuity" / "leases"


def shared_mc_local_dir(root: Path) -> Path:
    """Return the shared continuity/.mc-local directory across all linked worktrees."""
    return resolve_common_root(root) / "continuity" / ".mc-local"


@contextmanager
def workspace_lock(root: Path, *, writer=False):
    resolved = root.resolve()
    common_root = resolve_common_root(resolved)
    lock_dir = common_root / "continuity" / ".mc-local"
    lock_dir.mkdir(parents=True, exist_ok=True)
    state = resolved / "continuity" / ".mc-local"
    state.mkdir(parents=True, exist_ok=True)
    # Keep the lock file stable. Closing the descriptor releases the OS lock,
    # including on process exit. Windows supports locking beyond EOF.
    with (lock_dir / "lock").open("a+b") as handle:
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
    dest.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(4)
    temp = dest.parent / f".{dest.name}.{os.getpid()}.{token}.tmp"
    backoffs = (0.025, 0.04, 0.06, 0.08, 0.1)
    try:
        _stage(temp, data)
        last_err: PermissionError | None = None
        for attempt, delay in enumerate(backoffs):
            try:
                os.replace(temp, dest)
                return
            except PermissionError as exc:
                last_err = exc
                if attempt < len(backoffs) - 1:
                    time.sleep(delay)
        assert last_err is not None
        raise last_err
    except Exception:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def atomic_write_exclusive(dest: Path, data: bytes):
    """Write a new file exclusively (fail if it already exists) with fsync."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(dest), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
    except Exception:
        try:
            dest.unlink(missing_ok=True)
        except OSError:
            pass
        raise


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
