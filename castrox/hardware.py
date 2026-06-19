"""Deteccao de hardware - adapta otimizacoes a qualquer PC."""

import platform
import subprocess

import psutil

CREATE_NO_WINDOW = 0x08000000


def _run_ps(cmd: str, timeout: int = 20) -> str:
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True, text=True, timeout=timeout, creationflags=CREATE_NO_WINDOW,
        )
        return (r.stdout or "") + (r.stderr or "")
    except Exception:
        return ""


def detect_disks() -> list[dict]:
    disks = []
    try:
        out = _run_ps(
            "Get-PhysicalDisk | Select-Object FriendlyName, MediaType, Size, HealthStatus | ConvertTo-Json"
        )
        import json
        data = json.loads(out) if out.strip() else []
        if isinstance(data, dict):
            data = [data]
        for d in data:
            size_gb = round(int(d.get("Size", 0)) / (1024 ** 3), 1)
            disks.append({
                "name": d.get("FriendlyName", "?"),
                "type": str(d.get("MediaType", "Unknown")),
                "size_gb": size_gb,
                "health": d.get("HealthStatus", "?"),
            })
    except Exception:
        pass
    if not disks:
        disks.append({"name": "Disco C:", "type": "Unknown", "size_gb": 0, "health": "?"})
    return disks


def has_ssd() -> bool:
    return any("ssd" in d.get("type", "").lower() for d in detect_disks())


def has_hdd() -> bool:
    return any("hdd" in d.get("type", "").lower() for d in detect_disks())


def is_notebook() -> bool:
    out = _run_ps("(Get-WmiObject -Class Win32_Battery -ErrorAction SilentlyContinue) -ne $null")
    return out.strip().lower() == "true"


def is_win11() -> bool:
    try:
        build = int(platform.version().split(".")[2])
        return build >= 22000
    except (IndexError, ValueError):
        return platform.release() == "11"


def get_hardware_profile() -> dict:
    mem = psutil.virtual_memory()
    ram_gb = round(mem.total / (1024 ** 3))
    disks = detect_disks()
    ssd = has_ssd()
    hdd = has_hdd()
    notebook = is_notebook()
    win11 = is_win11()
    win_ver = "11" if win11 else platform.release()

    suggested = "light"
    if ram_gb <= 8 or notebook:
        suggested = "notebook"
    elif ram_gb >= 16 and ssd:
        suggested = "dev"

    return {
        "os": f"Windows {win_ver}",
        "os_build": platform.version()[:30],
        "is_win11": win11,
        "is_win10": not win11,
        "cpu": (platform.processor() or "CPU")[:50],
        "cores": psutil.cpu_count(logical=False) or 0,
        "threads": psutil.cpu_count(logical=True) or 0,
        "ram_gb": ram_gb,
        "ram_percent": mem.percent,
        "disks": disks,
        "has_ssd": ssd,
        "has_hdd": hdd,
        "is_notebook": notebook,
        "suggested_profile": suggested,
    }


def get_live_stats() -> dict:
    mem = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=0.3)
    disk = psutil.disk_usage("C:\\")
    procs = []
    for p in sorted(psutil.process_iter(["name", "memory_info"]), key=lambda x: x.info["memory_info"].rss, reverse=True)[:5]:
        try:
            procs.append({
                "name": p.info["name"],
                "ram_mb": round(p.info["memory_info"].rss / (1024 * 1024), 1),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return {
        "cpu_percent": cpu,
        "ram_percent": mem.percent,
        "ram_used_gb": round(mem.used / (1024 ** 3), 1),
        "ram_total_gb": round(mem.total / (1024 ** 3), 1),
        "disk_free_gb": round(disk.free / (1024 ** 3), 1),
        "disk_percent": disk.percent,
        "top_processes": procs,
    }
