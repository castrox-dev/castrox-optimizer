"""Informacoes do sistema e otimizacoes de energia."""

import subprocess

import psutil

from castrox.cleanup import format_size
from castrox.hardware import get_hardware_profile

CREATE_NO_WINDOW = 0x08000000


def get_system_info() -> dict:
    hw = get_hardware_profile()
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("C:\\")
    return {
        **hw,
        "ram_used": mem.used,
        "ram_percent": mem.percent,
        "disk_total": disk.total,
        "disk_free": disk.free,
        "disk_percent": disk.percent,
    }


def set_ultimate_performance() -> list[str]:
    results = []
    try:
        r = subprocess.run(
            ["powercfg", "-duplicatescheme", "e9a42b02-d5df-448d-aa00-03f14749eb61"],
            capture_output=True, text=True, timeout=15, creationflags=CREATE_NO_WINDOW,
        )
        guid = "e9a42b02-d5df-448d-aa00-03f14749eb61"
        for line in (r.stdout or "").splitlines():
            if "GUID" in line.upper():
                parts = line.split(":")
                if len(parts) >= 2:
                    guid = parts[-1].strip().split()[0]
                    break
        subprocess.run(["powercfg", "/setactive", guid], capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW)
        results.append("[OK] Plano Ultimate Performance ativado")
    except Exception as e:
        results.append(f"[ERRO] Plano energia: {e}")

    try:
        subprocess.run(["powercfg", "/hibernate", "off"], capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW)
        results.append("[OK] Hibernacao desabilitada")
    except Exception as e:
        results.append(f"[ERRO] Hibernacao: {e}")
    return results


def disable_visual_animations() -> list[str]:
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Set-ItemProperty -Path 'HKCU:\\Control Panel\\Desktop' -Name 'DragFullWindows' -Value '0';"
             "Set-ItemProperty -Path 'HKCU:\\Control Panel\\Desktop' -Name 'MenuShowDelay' -Value '0';"
             "Set-ItemProperty -Path 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced' -Name 'ListviewAlphaSelect' -Value 0;"
             "Set-ItemProperty -Path 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced' -Name 'TaskbarAnimations' -Value 0"],
            capture_output=True, timeout=15, creationflags=CREATE_NO_WINDOW,
        )
        return ["[OK] Animacoes extras desabilitadas"]
    except Exception as e:
        return [f"[ERRO] Animacoes: {e}"]


def optimize_disks(hardware: dict | None = None) -> list[str]:
    hw = hardware or get_hardware_profile()
    results = []
    try:
        if hw.get("has_ssd"):
            subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "Get-PhysicalDisk | Where-Object MediaType -eq 'SSD' | ForEach-Object { "
                 "Get-Partition -DiskNumber $_.DeviceID -ErrorAction SilentlyContinue | "
                 "Where-Object DriveLetter | ForEach-Object { "
                 "Optimize-Volume -DriveLetter $_.DriveLetter -ReTrim -ErrorAction SilentlyContinue } }"],
                capture_output=True, timeout=180, creationflags=CREATE_NO_WINDOW,
            )
            results.append("[OK] TRIM executado nos SSDs")
        if hw.get("has_hdd"):
            subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "Get-PhysicalDisk | Where-Object MediaType -eq 'HDD' | ForEach-Object { "
                 "Get-Partition -DiskNumber $_.DeviceID -ErrorAction SilentlyContinue | "
                 "Where-Object DriveLetter | ForEach-Object { "
                 "Optimize-Volume -DriveLetter $_.DriveLetter -Defrag -ErrorAction SilentlyContinue } }"],
                capture_output=True, timeout=300, creationflags=CREATE_NO_WINDOW,
            )
            results.append("[OK] Defrag executado nos HDDs")
        if not hw.get("has_ssd") and not hw.get("has_hdd"):
            results.append("[INFO] Tipo de disco nao detectado - pulando otimizacao de disco")
    except Exception as e:
        results.append(f"[INFO] Disco: {e}")
    return results


def create_restore_point(description: str = "CASTROX Optimizer Backup") -> list[str]:
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Enable-ComputerRestore -Drive 'C:\\' -ErrorAction SilentlyContinue;"
             f"Checkpoint-Computer -Description '{description}' -RestorePointType 'MODIFY_SETTINGS'"],
            capture_output=True, text=True, timeout=120, creationflags=CREATE_NO_WINDOW,
        )
        return [f"[OK] Ponto de restauracao: {description}"]
    except Exception as e:
        return [f"[AVISO] Restauracao: {e}"]
