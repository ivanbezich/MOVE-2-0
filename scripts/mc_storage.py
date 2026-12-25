"""Compatibility shim for mc_storage.py -> mission_control_storage.py."""
import pathlib
import runpy
import sys

if __package__:
    from . import mission_control_storage as _target
else:
    import mission_control_storage as _target

globals().update({k: v for k, v in _target.__dict__.items() if not k.startswith("__")})

if __name__ == "__main__":
    target_path = str(pathlib.Path(__file__).with_name("mission_control_storage.py"))
    sys.argv[0] = target_path
    runpy.run_path(target_path, run_name="__main__")
