"""Windows-only disposable boundary probe. No model, user prompt or shell."""
import ctypes as c
from ctypes import wintypes as w
from contextlib import ExitStack
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import secrets
import subprocess
import tempfile


P, D, Z = c.c_void_p, w.DWORD, c.c_size_t
k = c.WinDLL("kernel32", use_last_error=True)
a = c.WinDLL("advapi32", use_last_error=True)
u = c.WinDLL("userenv", use_last_error=True)


class Startup(c.Structure):
    _fields_ = [("cb", D), ("reserved", P), ("desktop", P), ("title", P),
                ("coords", D * 7), ("flags", D), ("show", w.WORD),
                ("extra", w.WORD), ("data", P), ("stdin", P), ("stdout", P),
                ("stderr", P), ("attributes", P)]


class Process(c.Structure):
    _fields_ = [("process", P), ("thread", P), ("pid", D), ("tid", D)]


class Capabilities(c.Structure):
    _fields_ = [("sid", P), ("list", P), ("count", D), ("reserved", D)]


def check(ok, stage):
    if not ok:
        err = c.get_last_error()
        raise OSError(err, stage + ": " + c.FormatError(err))


def remove_profile(name):
    if u.DeleteAppContainerProfile(name) != 0:
        raise RuntimeError("temporary profile cleanup failed: " + name)


def token_info(token, kind):
    buf = c.create_string_buffer(4 if kind in (29, 46) else 4096)
    check(a.GetTokenInformation(token, kind, buf, len(buf), c.byref(D())),
          "token class %d" % kind)
    return buf


def verify(process, sid):
    token = P()
    check(a.OpenProcessToken(process, 8, c.byref(token)), "open token")
    try:
        actual = token_info(token, 31)
        if not a.EqualSid(P.from_buffer(actual), sid):
            raise PermissionError("wrong container SID")
        for kind, expected in ((29, 1), (30, 0), (46, 1)):
            if D.from_buffer(token_info(token, kind)).value != expected:
                raise PermissionError("token class %d mismatch" % kind)
        child = D()
        check(k.GetProcessMitigationPolicy(process, 13, c.byref(child), 4), "child policy")
        if child.value != 1:
            raise PermissionError("child creation allowed")
    finally:
        k.CloseHandle(token)


def stage(temp, sid):
    """Build the fixed canary and allow only this container to execute the copy."""
    programs = Path(os.environ["ProgramFiles(x86)"])
    vc = programs / "Microsoft Visual Studio/18/BuildTools/VC/Tools/MSVC/14.51.36231"
    kit = programs / "Windows Kits/10"
    version = "10.0.26100.0"
    exe = temp / "canary.exe"
    includes = [vc / "include"] + [kit / "Include" / version / part
                                    for part in ("ucrt", "um", "shared")]
    libs = [vc / "lib/x64"] + [kit / "Lib" / version / part / "x64" for part in ("ucrt", "um")]
    source = Path(__file__).with_name("native_workshop_canary.c").resolve()
    clean = {key: os.environ[key] for key in ("SystemRoot", "TEMP", "TMP")}
    subprocess.run([vc / "bin/Hostx64/x64/cl.exe", "/nologo", "/MT", "/W4", "/WX",
                    "/std:c17", "/D_CRT_SECURE_NO_WARNINGS", *["/I" + str(d) for d in includes],
                    str(source), "/Fe:" + str(exe), "/link", "kernel32.lib",
                    *["/LIBPATH:" + str(d) for d in libs]], cwd=temp, env=clean,
                   check=True, timeout=45)
    text = w.LPWSTR()
    check(a.ConvertSidToStringSidW(sid, c.byref(text)), "SID conversion")
    try:
        subprocess.run([Path(os.environ["SystemRoot"]) / "System32/icacls.exe",
                        exe, "/grant", "*" + text.value + ":(RX)"], check=True,
                       stdout=subprocess.DEVNULL, timeout=10)
    finally:
        k.LocalFree(text)
    return exe


def probe():
    with ExitStack() as stack:
        sid = P()
        name = "MOVE.Test." + secrets.token_hex(16)
        result = u.CreateAppContainerProfile(name, name, "Synthetic MOVE canary",
                                             None, 0, c.byref(sid))
        if result != 0:
            raise PermissionError("profile creation failed: %08x" % (result & 0xffffffff))
        stack.callback(remove_profile, name)
        stack.callback(a.FreeSid, sid)
        size = Z()
        k.InitializeProcThreadAttributeList(None, 4, 0, c.byref(size))
        attributes = c.create_string_buffer(size.value)
        check(k.InitializeProcThreadAttributeList(attributes, 4, 0, c.byref(size)), "init")
        stack.callback(k.DeleteProcThreadAttributeList, attributes)
        temp = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        marker = temp / "public.txt"
        marker.write_bytes(b"synthetic")
        read, send = os.pipe()
        recv, write = os.pipe()
        for fd in (read, send, recv, write):
            stack.callback(os.close, fd)
        handles = (P * 2)(msvcrt.get_osfhandle(read), msvcrt.get_osfhandle(write))
        startup = Startup(cb=c.sizeof(Startup), flags=0x100, stdin=handles[0],
                          stdout=handles[1], stderr=handles[1], attributes=c.addressof(attributes))
        # SECURITY_CAPABILITIES, ALL_APPLICATION_PACKAGES_POLICY opt-out,
        # CHILD_PROCESS_RESTRICTED and the two explicit pipe handles.
        values = [(0x20009, Capabilities(sid)), (0x2000F, D(1)),
                  (0x2000E, D(1)), (0x20002, handles)]
        for key, value in values:
            check(k.UpdateProcThreadAttribute(attributes, 0, Z(key), c.byref(value),
                                              Z(c.sizeof(value)), None, None), hex(key))
        root = Path(os.environ["SystemRoot"])
        environment = {"SystemRoot": str(root), "SystemDrive": root.drive,
                       "WINDIR": str(root), "PATH": str(root / "System32"),
                       "TEMP": str(temp), "TMP": str(temp), "USERPROFILE": str(temp),
                       "APPDATA": str(temp), "LOCALAPPDATA": str(temp)}
        env = c.create_unicode_buffer("".join(f"{key}={value}\0" for key, value in
                                             sorted(environment.items(), key=lambda p: p[0].upper())))
        exe = stage(temp, sid)
        command = subprocess.list2cmdline([str(exe), str(marker), str(temp / "write.tmp")])
        pi = Process()
        try:
            for handle in handles:
                os.set_handle_inheritable(handle, True)
            # CREATE_SUSPENDED | CREATE_NO_WINDOW | EXTENDED_STARTUPINFO_PRESENT | UNICODE
            k.CreateProcessW.argtypes = [w.LPCWSTR, w.LPWSTR, P, P, w.BOOL, D, P,
                                         w.LPCWSTR, c.POINTER(Startup), c.POINTER(Process)]
            c.set_last_error(0)
            check(k.CreateProcessW(str(exe), c.create_unicode_buffer(command), None,
                                   None, True, 0x08080404, env, str(root / "System32"),
                                   c.byref(startup), c.byref(pi)), "restricted launch")
        finally:
            for handle in handles:
                os.set_handle_inheritable(handle, False)
        proc = P(pi.process)
        stack.callback(k.CloseHandle, proc)
        stack.callback(k.CloseHandle, P(pi.thread))
        stack.callback(k.WaitForSingleObject, proc, 3000)
        stack.callback(k.TerminateProcess, proc, 1)
        return run_canary(proc, sid, pi.thread, send, recv)


def run_canary(proc, sid, thread, send, recv):
    verify(proc, sid)
    challenge = secrets.token_hex(32)
    os.write(send, (challenge + "\n").encode())
    if k.ResumeThread(P(thread)) != 1:
        raise PermissionError("resume")
    if k.WaitForSingleObject(proc, 5000) != 0:
        raise TimeoutError("canary timeout")
    code = D()
    check(k.GetExitCodeProcess(proc, c.byref(code)), "exit")
    if code.value:
        raise PermissionError("canary exit 0x%08x" % code.value)
    available = D()
    check(k.PeekNamedPipe(P(msvcrt.get_osfhandle(recv)),
                          None, 0, None, c.byref(available), None), "pipe")
    if not 0 < available.value < 128 or os.read(recv, available.value).strip() != (
            challenge + ":denied").encode():
        raise PermissionError("canary mismatch")
    return {"session": hashlib.sha256(challenge.encode()).hexdigest(),
            "temporary_read_write": "denied", "inference": "withheld"}


if __name__ == "__main__":
    print(json.dumps(probe()))
