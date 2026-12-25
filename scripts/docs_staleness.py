"""Compatibility shim for docs_staleness.py -> docs_staleness_checker.py."""
import pathlib
import runpy
import sys

if __package__:
    from . import docs_staleness_checker as _target
else:
    import docs_staleness_checker as _target

globals().update({k: v for k, v in _target.__dict__.items() if not k.startswith("__")})

if __name__ == "__main__":
    target_path = str(pathlib.Path(__file__).with_name("docs_staleness_checker.py"))
    sys.argv[0] = target_path
    runpy.run_path(target_path, run_name="__main__")
