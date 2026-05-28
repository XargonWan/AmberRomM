#!/usr/bin/env python3

import sys
import os

# Raise open file limit as high as possible (EMFILE workaround)
import resource as _rsrc
try:
    _soft, _hard = _rsrc.getrlimit(_rsrc.RLIMIT_NOFILE)
    _rsrc.setrlimit(_rsrc.RLIMIT_NOFILE, (_hard, _hard))
except Exception:
    pass

_app_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _app_dir)

_log_dir = os.environ.get("AMBEROMM_EXEC_DIR", os.getcwd())
_crash_log = os.path.join(_log_dir, "amberomm_crash.log")

def _crash(msg):
    """Write to crash log (always writable, survives everything)."""
    try:
        with open(_crash_log, "a") as f:
            f.write(msg + "\n")
    except Exception:
        pass
    print(msg, file=sys.stderr)

_crash(f"AmbeRomM starting from {_app_dir}")
_crash(f"Python {sys.version}")
_crash(f"CWD={os.getcwd()}")

# Bootstrap logging early
from core import log as log
log.log("AmbeRomM starting")

try:
    from ui.app import AmbeRommApp
except Exception as e:
    import traceback
    _crash(f"IMPORT ERROR: {e}")
    traceback.print_exc()
    try:
        with open(_crash_log, "a") as f:
            traceback.print_exc(file=f)
    except Exception:
        pass
    log.log(f"FATAL import: {e}")
    sys.exit(1)


def main():
    try:
        app = AmbeRommApp()
    except Exception as e:
        import traceback
        _crash(f"INIT ERROR: {e}")
        traceback.print_exc()
        try:
            with open(_crash_log, "a") as f:
                traceback.print_exc(file=f)
        except Exception:
            pass
        log.log(f"FATAL init: {e}")
        sys.exit(1)
    app.run_safe()


if __name__ == "__main__":
    main()
