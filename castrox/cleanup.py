"""Limpeza de arquivos temporarios e caches."""

import os
import shutil
import subprocess
from pathlib import Path


def _dir_size(path: str) -> int:
    total = 0
    try:
        for root, _, files in os.walk(path):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                except OSError:
                    pass
    except OSError:
        pass
    return total


def _clean_dir(path: str) -> tuple[int, int]:
    freed = 0
    count = 0
    if not os.path.isdir(path):
        return 0, 0
    for item in Path(path).iterdir():
        try:
            if item.is_file():
                size = item.stat().st_size
                item.unlink()
                freed += size
                count += 1
            elif item.is_dir():
                size = _dir_size(str(item))
                shutil.rmtree(str(item), ignore_errors=True)
                freed += size
                count += 1
        except OSError:
            pass
    return freed, count


def format_size(b: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if b < 1024:
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} TB"


def clean_temp_files() -> list[str]:
    results = []
    total_freed = 0
    paths = [
        os.environ.get("TEMP", ""),
        os.environ.get("TMP", ""),
        r"C:\Windows\Temp",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Temp"),
    ]
    for p in set(paths):
        if p and os.path.isdir(p):
            freed, count = _clean_dir(p)
            total_freed += freed
            results.append(f"[OK] {p}: {count} itens, {format_size(freed)} liberados")
    results.append(f"--- Total: {format_size(total_freed)} liberados")
    return results


def clean_prefetch() -> list[str]:
    freed, count = _clean_dir(r"C:\Windows\Prefetch")
    return [f"[OK] Prefetch: {count} itens, {format_size(freed)} liberados"]


def empty_recycle_bin() -> list[str]:
    try:
        subprocess.run(
            ["powershell", "-Command", "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"],
            capture_output=True, timeout=60, creationflags=0x08000000,
        )
        return ["[OK] Lixeira esvaziada"]
    except Exception as e:
        return [f"[ERRO] Lixeira: {e}"]


def clean_windows_update_cache() -> list[str]:
    results = []
    try:
        subprocess.run(["net", "stop", "wuauserv"], capture_output=True, timeout=30, creationflags=0x08000000)
        freed, count = _clean_dir(r"C:\Windows\SoftwareDistribution\Download")
        subprocess.run(["net", "start", "wuauserv"], capture_output=True, timeout=30, creationflags=0x08000000)
        results.append(f"[OK] Cache Windows Update: {count} itens, {format_size(freed)}")
    except Exception as e:
        results.append(f"[ERRO] Cache Update: {e}")
    return results


def clean_dns_cache() -> list[str]:
    try:
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True, timeout=15, creationflags=0x08000000)
        return ["[OK] Cache DNS limpo"]
    except Exception as e:
        return [f"[ERRO] DNS: {e}"]


def run_full_cleanup(include_update: bool = False) -> list[str]:
    results = []
    results.extend(clean_temp_files())
    results.extend(clean_prefetch())
    results.extend(empty_recycle_bin())
    results.extend(clean_dns_cache())
    if include_update:
        results.extend(clean_windows_update_cache())
    return results
