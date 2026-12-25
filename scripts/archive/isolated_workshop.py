"""One-shot synthetic qualification only. No live participant or general input."""
import hashlib
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import threading
import time

HARNESS = "move-node-wasm-probe-v1"
# (module (memory (export "memory") 1 1)
#   (func (export "reply") (param i32) (result i32) local.get 0))
PROBE = bytes.fromhex(
    "0061736d01000000 01060160017f017f 03020100 050401010101 "
    "071202066d656d6f72790200057265706c790000 0a0601040020000b"
)


class Probe:
    """Fresh process and private pipes. The trusted coordinator owns lifecycle."""

    def __init__(self):
        self.events = []
        self._lines = queue.Queue()
        self._used = False
        self._revoked = threading.Event()
        self._lock = threading.Lock()

    def __enter__(self):
        if self.events:
            raise RuntimeError("one process per session")
        node = shutil.which("node")
        if not node:
            raise RuntimeError("Node required")
        host = Path(__file__).with_suffix(".cjs").read_text(encoding="utf8")
        self._process = subprocess.Popen(
            [node, "--permission", "--wasm-max-mem-pages=1", "--wasm-max-table-size=0",
             "--max-old-space-size=32", "-e", host],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            env={k: os.environ[k] for k in ("SystemRoot",) if k in os.environ},
            text=True, encoding="ascii", close_fds=True)
        self.events.append("started")
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()
        try:
            self._send(PROBE.hex())
            ready = self._receive(time.monotonic() + 5)
            self.sid = ready["sid"]
            self._inventory = dict(sid=self.sid, pid=self._process.pid,
                                   digest=hashlib.sha256(PROBE).hexdigest(),
                                   imports=[], size=65536,
                                   denied=["fs.read", "fs.write", "child", "worker",
                                           "addons", "wasi"])
            if not self.sid or ready != self._inventory:
                raise PermissionError("inventory")
            self.snapshot = hashlib.sha256(json.dumps(ready, sort_keys=True).encode()).hexdigest()
            self.events.append("ready")
            return self
        except BaseException:
            self.close()
            raise

    def _read(self):
        for line in self._process.stdout:
            self._lines.put(line)
        self._lines.put(None)

    def _send(self, line):
        self._process.stdin.write(line + "\n")
        self._process.stdin.flush()

    def _receive(self, deadline):
        try:
            line = self._lines.get(timeout=max(0, deadline - time.monotonic()))
        except queue.Empty:
            raise TimeoutError("guest deadline") from None
        if not line or self._revoked.is_set():
            raise PermissionError("session ended")
        return json.loads(line)

    def revoke(self):
        with self._lock:
            self._revoked.set()
            self._process.kill()

    def close(self):
        if self.events[-1] == "closed":
            return
        self.revoke()
        self._process.wait(timeout=3)
        self._reader.join(timeout=3)
        self._process.stdout.close()
        self._process.stdin.close()
        self.events.append("closed")

    def __exit__(self, *exc):
        self.close()

    def exercise(self, run, refresh, clock):
        """Use only a simulated onboarding run. Refresh returns evidence and grant."""
        with self._lock:
            if self._used or self._revoked.is_set():
                raise PermissionError("closed")
            self._used = True
        deadline = time.monotonic() + 3
        try:
            now = clock()
            evidence, grant = refresh(now)
            scope = evidence.session.scope
            sender = scope.binding
            if (not evidence.session.proof.simulated or sender.harness != HARNESS
                    or sender.session != self.sid or scope.snapshot != self.snapshot
                    or scope.mode != "strict" or scope.purpose != "workshop"
                    or run.authorize(self.sid, evidence, grant, now).outcome != "authorized"):
                raise PermissionError("assignment")
            with self._lock:
                delivery = clock()
                remaining = (grant.validity.end - delivery).total_seconds()
                deadline = min(deadline, time.monotonic() + remaining)
                if self._revoked.is_set() or delivery < now or time.monotonic() >= deadline:
                    raise PermissionError("expired or revoked")
                self._send(json.dumps(dict(sid=self.sid, input="MOVE-PROBE")))
                self.events.append("sent")
            reply = self._receive(deadline)
            if reply != dict(self._inventory, output=b"MOVE-PROBE".hex()):
                raise PermissionError("return drift")
            now = clock()
            evidence, grant = refresh(now)
            with self._lock:
                if (self._revoked.is_set() or now < delivery or time.monotonic() >= deadline or
                        run.accept_return(self.sid, evidence, grant, sender, now).outcome != "accepted"):
                    raise PermissionError("return denied")
                self.events.append("accepted")
        finally:
            self.close()
            run.close(self.sid, clock())
