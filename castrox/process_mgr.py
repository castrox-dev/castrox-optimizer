"""Gerenciador de subprocessos com cancelamento."""

import subprocess
from typing import Optional

CREATE_NO_WINDOW = 0x08000000


class ProcessManager:
    def __init__(self):
        self._procs: list[subprocess.Popen] = []
        self.cancelled = False

    def reset(self):
        self.cancelled = False
        self._procs.clear()

    def cancel_all(self):
        self.cancelled = True
        for p in self._procs:
            try:
                if p.poll() is None:
                    p.terminate()
            except Exception:
                pass
        self._procs.clear()

    def run(self, cmd: list[str], timeout: int = 120, text: bool = True) -> tuple[int, str]:
        if self.cancelled:
            return -1, "cancelado"
        try:
            p = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=text, creationflags=CREATE_NO_WINDOW,
            )
            self._procs.append(p)
            out, err = p.communicate(timeout=timeout)
            self._procs.remove(p)
            return p.returncode, (out or "") + (err or "")
        except subprocess.TimeoutExpired:
            p.kill()
            if p in self._procs:
                self._procs.remove(p)
            return -2, "timeout"
        except Exception as e:
            return -1, str(e)


_proc_mgr = ProcessManager()


def get_process_manager() -> ProcessManager:
    return _proc_mgr
