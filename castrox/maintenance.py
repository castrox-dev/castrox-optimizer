"""Manutencao do sistema."""

import subprocess

CREATE_NO_WINDOW = 0x08000000


def run_sfc() -> list[str]:
    try:
        r = subprocess.run(
            ["sfc", "/scannow"],
            capture_output=True, text=True, timeout=600, creationflags=CREATE_NO_WINDOW,
        )
        out = (r.stdout or "") + (r.stderr or "")
        if "não encontrou" in out.lower() or "did not find" in out.lower() or r.returncode == 0:
            return ["[OK] SFC concluido - verifique o log em C:\\Windows\\Logs\\CBS\\CBS.log"]
        return [f"[INFO] SFC finalizado (codigo {r.returncode})"]
    except subprocess.TimeoutExpired:
        return ["[INFO] SFC ainda rodando em background (pode levar 15+ min)"]
    except Exception as e:
        return [f"[ERRO] SFC: {e}"]


def run_dism() -> list[str]:
    try:
        r = subprocess.run(
            ["DISM", "/Online", "/Cleanup-Image", "/RestoreHealth"],
            capture_output=True, text=True, timeout=900, creationflags=CREATE_NO_WINDOW,
        )
        return [f"[OK] DISM concluido (codigo {r.returncode})"]
    except subprocess.TimeoutExpired:
        return ["[INFO] DISM ainda rodando (pode levar 20+ min)"]
    except Exception as e:
        return [f"[ERRO] DISM: {e}"]


def run_chkdsk() -> list[str]:
    try:
        r = subprocess.run(
            ["chkdsk", "C:", "/scan"],
            capture_output=True, text=True, timeout=300, creationflags=CREATE_NO_WINDOW,
        )
        return ["[OK] Verificacao de disco C: concluida", (r.stdout or "")[-200:]]
    except Exception as e:
        return [f"[ERRO] chkdsk: {e}"]
