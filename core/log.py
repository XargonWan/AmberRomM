import os
import sys

_LOG_FILE = None
_DEBUG = True


def _ensure_logfile():
    global _LOG_FILE
    if _LOG_FILE is not None:
        return
    # Try write locations in order
    dirs = [
        os.environ.get("AMBEROMM_EXEC_DIR", ""),
        os.getcwd(),
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "/tmp",
    ]
    for d in dirs:
        if not d:
            continue
        path = os.path.join(d, "amberomm.log")
        try:
            _LOG_FILE = open(path, "a", buffering=1)
            return
        except Exception:
            continue
    _LOG_FILE = sys.stderr


def log(msg):
    if not _DEBUG:
        return
    _ensure_logfile()
    line = f"[{os.path.basename(sys.argv[0]) if sys.argv else 'amberomm'}] {msg}"
    print(line, file=sys.stderr)
    _LOG_FILE.write(line + "\n")
