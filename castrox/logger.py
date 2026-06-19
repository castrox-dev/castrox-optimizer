"""Log em arquivo para uso em qualquer PC."""

import os
from datetime import datetime

from castrox.config import LOG_DIR


def ensure_log_dir():
    os.makedirs(LOG_DIR, exist_ok=True)


def log(msg: str, also_print: bool = False):
    ensure_log_dir()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    path = os.path.join(LOG_DIR, f"castrox_{datetime.now():%Y%m%d}.log")
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass
    if also_print:
        print(line)


def get_log_path() -> str:
    ensure_log_dir()
    return os.path.join(LOG_DIR, f"castrox_{datetime.now():%Y%m%d}.log")
