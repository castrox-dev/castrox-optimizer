"""Telemetria completa v3 - com backup/restore."""

import os
import subprocess

from castrox.config import HOSTS_MARKER
from castrox.firewall import add_firewall_rules
from castrox.logger import log
from castrox.registry_tweaks import apply_tweaks, get_telemetry_tweak_ids
from castrox.services import apply_services, get_telemetry_service_names

CREATE_NO_WINDOW = 0x08000000
HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"

TELEMETRY_TASKS = [
    r"\Microsoft\Windows\Application Experience\Microsoft Compatibility Appraiser",
    r"\Microsoft\Windows\Application Experience\ProgramDataUpdater",
    r"\Microsoft\Windows\Application Experience\AitAgent",
    r"\Microsoft\Windows\Autochk\Proxy",
    r"\Microsoft\Windows\Customer Experience Improvement Program\Consolidator",
    r"\Microsoft\Windows\Customer Experience Improvement Program\UsbCeip",
    r"\Microsoft\Windows\DiskDiagnostic\Microsoft-Windows-DiskDiagnosticDataCollector",
    r"\Microsoft\Windows\Feedback\Siuf\DmClient",
    r"\Microsoft\Windows\Feedback\Siuf\DmClientOnScenarioDownload",
    r"\Microsoft\Windows\Windows Error Reporting\QueueReporting",
    r"\Microsoft\Windows\Maps\MapsUpdateTask",
    r"\Microsoft\Windows\Maps\MapsToastTask",
    r"\Microsoft\Windows\Shell\FamilySafetyMonitor",
    r"\Microsoft\Windows\Shell\FamilySafetyRefreshTask",
    r"\Microsoft\Windows\Maintenance\WinSAT",
]

HOSTS_ENTRIES = [
    "0.0.0.0 vortex.data.microsoft.com",
    "0.0.0.0 vortex-win.data.microsoft.com",
    "0.0.0.0 telecommand.telemetry.microsoft.com",
    "0.0.0.0 telecommand.telemetry.microsoft.com.nsatc.net",
    "0.0.0.0 oca.telemetry.microsoft.com",
    "0.0.0.0 sqm.telemetry.microsoft.com",
    "0.0.0.0 watson.telemetry.microsoft.com",
    "0.0.0.0 watson.ppe.telemetry.microsoft.com",
    "0.0.0.0 redir.metaservices.microsoft.com",
    "0.0.0.0 settings-win.data.microsoft.com",
    "0.0.0.0 ipevo.data.microsoft.com",
    "0.0.0.0 df.telemetry.microsoft.com",
    "0.0.0.0 reports.wes.df.telemetry.microsoft.com",
    "0.0.0.0 wes.df.telemetry.microsoft.com",
    "0.0.0.0 services.wes.df.telemetry.microsoft.com",
    "0.0.0.0 ues.df.telemetry.microsoft.com",
    "0.0.0.0 geo.wes.df.telemetry.microsoft.com",
]


def disable_telemetry_tasks() -> list[str]:
    results = []
    for task in TELEMETRY_TASKS:
        try:
            r = subprocess.run(
                ["schtasks", "/Change", "/TN", task, "/DISABLE"],
                capture_output=True, text=True, timeout=15, creationflags=CREATE_NO_WINDOW,
            )
            short = task.split("\\")[-1]
            results.append(f"[{'OK' if r.returncode == 0 else 'SKIP'}] Tarefa: {short}")
        except Exception as e:
            results.append(f"[SKIP] {task}: {e}")
    return results


def enable_telemetry_tasks(task_states: list[dict]) -> list[str]:
    results = []
    state_map = {t["path"]: t.get("state", "unknown") for t in task_states}
    for task in TELEMETRY_TASKS:
        prev = state_map.get(task, "unknown")
        if prev == "enabled":
            try:
                subprocess.run(
                    ["schtasks", "/Change", "/TN", task, "/ENABLE"],
                    capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW,
                )
                results.append(f"[OK] Tarefa reabilitada: {task.split(chr(92))[-1]}")
            except Exception:
                pass
    if not results:
        results.append("[OK] Tarefas: nenhuma alteracao necessaria")
    return results


def block_telemetry_hosts() -> list[str]:
    try:
        with open(HOSTS_PATH, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        if HOSTS_MARKER in content:
            return ["[OK] Hosts ja bloqueado (CASTROX)"]
        block = "\n" + HOSTS_MARKER + "\n" + "\n".join(HOSTS_ENTRIES) + "\n"
        with open(HOSTS_PATH, "a", encoding="utf-8") as f:
            f.write(block)
        log("Hosts block aplicado")
        return [f"[OK] {len(HOSTS_ENTRIES)} dominios bloqueados no hosts"]
    except PermissionError:
        return ["[ERRO] Sem permissao para editar hosts"]
    except Exception as e:
        return [f"[ERRO] Hosts: {e}"]


def restore_hosts_from_backup(backup_path: str | None) -> list[str]:
    if backup_path and os.path.isfile(backup_path):
        try:
            import shutil
            shutil.copy2(backup_path, HOSTS_PATH)
            return [f"[OK] Hosts restaurado de: {backup_path}"]
        except Exception as e:
            return [f"[ERRO] Hosts restore: {e}"]
    # Remove CASTROX block only
    try:
        with open(HOSTS_PATH, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        out = []
        skip = False
        for line in lines:
            if HOSTS_MARKER in line:
                skip = True
                continue
            if skip and line.strip() == "":
                skip = False
                continue
            if skip and line.startswith("0.0.0.0"):
                continue
            if skip:
                skip = False
            out.append(line)
        with open(HOSTS_PATH, "w", encoding="utf-8") as f:
            f.writelines(out)
        return ["[OK] Bloco CASTROX removido do hosts"]
    except Exception as e:
        return [f"[ERRO] Hosts: {e}"]


def apply_full_telemetry_removal(include_hosts: bool = True, include_firewall: bool = True) -> list[str]:
    results = ["=== TELEMETRIA CASTROX v3 ==="]
    results.extend(apply_tweaks(get_telemetry_tweak_ids()))
    results.extend(apply_services(get_telemetry_service_names()))
    results.extend(disable_telemetry_tasks())
    if include_hosts:
        results.extend(block_telemetry_hosts())
    if include_firewall:
        results.extend(add_firewall_rules())
    results.append("=== Telemetria concluida ===")
    return results
