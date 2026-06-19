"""Backup e restauracao completa v3."""

import json
import os
import shutil
import subprocess
from datetime import datetime

import winreg

from castrox.config import BACKUP_DIR, HOSTS_MARKER, LAST_BACKUP_FILE
from castrox.firewall import remove_firewall_rules
from castrox.logger import log
from castrox.registry_tweaks import TWEAK_LIST, get_reg, set_reg, REG_TYPES
from castrox.services import SERVICE_LIST, get_service_startup, set_service_startup
from castrox.startup_mgr import backup_startup_state, restore_startup_state
from castrox.telemetry import TELEMETRY_TASKS, enable_telemetry_tasks, restore_hosts_from_backup

CREATE_NO_WINDOW = 0x08000000

HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"


def ensure_backup_dir():
    os.makedirs(BACKUP_DIR, exist_ok=True)


def _backup_hosts(ts: str) -> str | None:
    if not os.path.isfile(HOSTS_PATH):
        return None
    dest = os.path.join(BACKUP_DIR, f"hosts_{ts}.bak")
    shutil.copy2(HOSTS_PATH, dest)
    return dest


def _query_task_state(task: str) -> str:
    try:
        r = subprocess.run(
            ["schtasks", "/Query", "/TN", task, "/FO", "LIST"],
            capture_output=True, text=True, timeout=10, creationflags=CREATE_NO_WINDOW,
        )
        if "Disabled" in (r.stdout or ""):
            return "disabled"
        if r.returncode == 0:
            return "enabled"
    except Exception:
        pass
    return "unknown"


def backup_all(label: str = "") -> tuple[str, list[str]]:
    ensure_backup_dir()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(BACKUP_DIR, f"backup_{ts}.json")
    hosts_bak = _backup_hosts(ts)

    data = {
        "version": "3.0",
        "timestamp": ts,
        "label": label or "CASTROX backup",
        "registry": [],
        "services": [],
        "tasks": [],
        "hosts_backup": hosts_bak,
        "hosts_had_castrox_block": False,
        "startup": backup_startup_state(),
        "firewall_castrox": True,
    }

    try:
        with open(HOSTS_PATH, encoding="utf-8", errors="ignore") as f:
            data["hosts_had_castrox_block"] = HOSTS_MARKER in f.read()
    except OSError:
        pass

    for t in TWEAK_LIST:
        val = get_reg(t["path"], t["name"])
        data["registry"].append({
            "id": t["id"], "path": t["path"], "name": t["name"],
            "value": val, "type": t.get("type", "dword"),
        })

    for svc in SERVICE_LIST:
        data["services"].append({
            "name": svc["name"],
            "startup": get_service_startup(svc["name"]),
        })

    for task in TELEMETRY_TASKS:
        data["tasks"].append({"path": task, "state": _query_task_state(task)})

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)

    with open(LAST_BACKUP_FILE, "w", encoding="utf-8") as f:
        json.dump({"path": path, "timestamp": ts}, f)

    log(f"Backup v3 criado: {path}")
    return path, [f"[OK] Backup completo: {path}"]


def list_backups() -> list[str]:
    ensure_backup_dir()
    files = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.startswith("backup_") and f.endswith(".json")],
        reverse=True,
    )
    return [os.path.join(BACKUP_DIR, f) for f in files]


def restore_backup(path: str | None = None) -> list[str]:
    ensure_backup_dir()
    if not path:
        if not os.path.isfile(LAST_BACKUP_FILE):
            return ["[ERRO] Nenhum backup encontrado."]
        with open(LAST_BACKUP_FILE, encoding="utf-8") as f:
            path = json.load(f).get("path")

    if not path or not os.path.isfile(path):
        return [f"[ERRO] Backup nao encontrado: {path}"]

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    results = [f"[INFO] Restauracao completa: {path}"]

    # Registry
    restored = 0
    for item in data.get("registry", []):
        if item.get("value") is None:
            continue
        reg_type = REG_TYPES.get(item.get("type", "dword"), winreg.REG_DWORD)
        ok, _ = set_reg(item["path"], item["name"], item["value"], reg_type)
        if ok:
            restored += 1
    results.append(f"[OK] Registry: {restored} valores")

    # Services
    svc_n = 0
    for item in data.get("services", []):
        startup = item.get("startup")
        if startup and startup != "Unknown":
            ok, _ = set_service_startup(item["name"], startup)
            if ok:
                svc_n += 1
    results.append(f"[OK] Servicos: {svc_n} restaurados")

    # Hosts
    hosts_bak = data.get("hosts_backup")
    if hosts_bak:
        results.extend(restore_hosts_from_backup(hosts_bak))
    elif not data.get("hosts_had_castrox_block"):
        results.extend(restore_hosts_from_backup(None))

    # Tasks
    results.extend(enable_telemetry_tasks(data.get("tasks", [])))

    # Startup
    results.extend(restore_startup_state(data.get("startup", {})))

    # Firewall
    results.extend(remove_firewall_rules())

    results.append("[OK] Restauracao completa! Reinicie o PC.")
    log(f"Restauracao completa: {path}")
    return results


def get_last_backup_path() -> str | None:
    if os.path.isfile(LAST_BACKUP_FILE):
        with open(LAST_BACKUP_FILE, encoding="utf-8") as f:
            return json.load(f).get("path")
    return None
