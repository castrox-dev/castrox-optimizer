"""Servicos Windows com perfis e controle individual."""

import re
import subprocess
from typing import Literal

CREATE_NO_WINDOW = 0x08000000

_ALL = ["light", "dev", "gamer", "notebook", "aggressive"]
_TEL = _ALL  # telemetria em todos perfis

SERVICE_LIST: list[dict] = [
    # ---- TELEMETRIA / COLETA ----
    {"name": "DiagTrack", "desc": "Connected User Experiences and Telemetry", "startup": "Disabled", "profiles": _TEL, "risk": "low", "category": "telemetry"},
    {"name": "dmwappushservice", "desc": "WAP Push Message Routing (telemetria)", "startup": "Disabled", "profiles": _TEL, "risk": "low", "category": "telemetry"},
    {"name": "diagnosticshub.standardcollector.service", "desc": "Diagnostics Hub Standard Collector", "startup": "Disabled", "profiles": _TEL, "risk": "low", "category": "telemetry"},
    {"name": "DcpSvc", "desc": "Data Collection and Publishing", "startup": "Disabled", "profiles": _TEL, "risk": "low", "category": "telemetry"},
    {"name": "WdiServiceHost", "desc": "Diagnostic Service Host", "startup": "Manual", "profiles": _TEL, "risk": "low", "category": "telemetry"},
    {"name": "WdiSystemHost", "desc": "Diagnostic System Host", "startup": "Manual", "profiles": _TEL, "risk": "low", "category": "telemetry"},
    {"name": "WerSvc", "desc": "Windows Error Reporting", "startup": "Disabled", "profiles": ["notebook", "aggressive"], "risk": "medium", "category": "telemetry"},
    {"name": "wercplsupport", "desc": "Error Reporting (Control Panel)", "startup": "Disabled", "profiles": ["aggressive"], "risk": "medium", "category": "telemetry"},
    {"name": "PcaSvc", "desc": "Program Compatibility Assistant", "startup": "Manual", "profiles": ["notebook", "aggressive"], "risk": "medium", "category": "telemetry"},
    {"name": "RetailDemo", "desc": "Modo demonstracao varejo", "startup": "Disabled", "profiles": _TEL, "risk": "low", "category": "telemetry"},

    # ---- PRIVACIDADE / LOCALIZACAO ----
    {"name": "MapsBroker", "desc": "Mapas offline", "startup": "Disabled", "profiles": _TEL, "risk": "low", "category": "privacy"},
    {"name": "lfsvc", "desc": "Geolocalizacao", "startup": "Disabled", "profiles": _TEL, "risk": "low", "category": "privacy"},
    {"name": "PhoneSvc", "desc": "Telefonia", "startup": "Disabled", "profiles": ["aggressive"], "risk": "low", "category": "privacy"},
    {"name": "RemoteRegistry", "desc": "Registro remoto", "startup": "Disabled", "profiles": ["aggressive"], "risk": "low", "category": "privacy"},

    # ---- XBOX ----
    {"name": "XblAuthManager", "desc": "Xbox Live Auth", "startup": "Disabled", "profiles": ["notebook", "aggressive"], "risk": "medium", "category": "xbox"},
    {"name": "XblGameSave", "desc": "Xbox Game Save", "startup": "Disabled", "profiles": ["notebook", "aggressive"], "risk": "medium", "category": "xbox"},
    {"name": "XboxGipSvc", "desc": "Xbox Accessories", "startup": "Disabled", "profiles": ["notebook", "aggressive"], "risk": "medium", "category": "xbox"},
    {"name": "XboxNetApiSvc", "desc": "Xbox Networking", "startup": "Disabled", "profiles": ["notebook", "aggressive"], "risk": "medium", "category": "xbox"},

    # ---- PERFORMANCE ----
    {"name": "WSearch", "desc": "Windows Search (indexacao)", "startup": "Manual", "profiles": ["notebook", "aggressive"], "risk": "medium", "category": "performance"},
    {"name": "SysMain", "desc": "Superfetch/SysMain", "startup": "Manual", "profiles": ["notebook"], "risk": "medium", "category": "performance"},
    {"name": "DoSvc", "desc": "Delivery Optimization", "startup": "Manual", "profiles": ["notebook", "aggressive"], "risk": "low", "category": "performance"},
    {"name": "Fax", "desc": "Fax", "startup": "Disabled", "profiles": ["aggressive"], "risk": "low", "category": "performance"},
    {"name": "wisvc", "desc": "Windows Insider", "startup": "Disabled", "profiles": ["aggressive"], "risk": "low", "category": "performance"},
    {"name": "WMPNetworkSvc", "desc": "WMP Sharing", "startup": "Disabled", "profiles": ["aggressive"], "risk": "low", "category": "performance"},
    {"name": "SSDPSRV", "desc": "SSDP Discovery (rede local)", "startup": "Manual", "profiles": ["aggressive"], "risk": "medium", "category": "performance"},
    {"name": "upnphost", "desc": "UPnP Device Host", "startup": "Manual", "profiles": ["aggressive"], "risk": "medium", "category": "performance"},
    {"name": "WbioSrvc", "desc": "Biometria Windows", "startup": "Manual", "profiles": ["aggressive"], "risk": "medium", "category": "performance"},
    {"name": "TabletInputService", "desc": "Touch Keyboard", "startup": "Manual", "profiles": ["aggressive"], "risk": "medium", "category": "performance"},

    # ---- OPCIONAIS ----
    {"name": "Spooler", "desc": "Impressao (opcional)", "startup": "Manual", "profiles": [], "risk": "high", "optional": True, "category": "optional"},
    {"name": "bthserv", "desc": "Bluetooth (opcional)", "startup": "Manual", "profiles": [], "risk": "high", "optional": True, "category": "optional"},
]

_START_MAP = {"Disabled": "disabled", "Manual": "demand", "Automatic": "auto"}


def _run(cmd: list[str], timeout: int = 30) -> tuple[bool, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=CREATE_NO_WINDOW)
        return r.returncode == 0, ((r.stdout or "") + (r.stderr or "")).strip()
    except Exception as e:
        return False, str(e)


def service_exists(name: str) -> bool:
    ok, _ = _run(["sc", "query", name])
    return ok


def get_service_status(name: str) -> str:
    ok, out = _run(["sc", "query", name])
    if not ok:
        return "N/A"
    for line in out.splitlines():
        if "STATE" in line:
            return line.split(":", 1)[-1].strip()
    return "?"


def get_service_startup(name: str) -> str:
    ok, out = _run(["sc", "qc", name])
    if not ok:
        return "Unknown"
    m = re.search(r"START_TYPE\s*:\s*\d+\s+(\w+)", out, re.I)
    if not m:
        return "Unknown"
    mapping = {"AUTO_START": "Automatic", "DEMAND_START": "Manual", "DISABLED": "Disabled", "BOOT_START": "Automatic", "SYSTEM_START": "Automatic"}
    return mapping.get(m.group(1).upper(), "Unknown")


def set_service_startup(name: str, startup: Literal["Disabled", "Manual", "Automatic"]) -> tuple[bool, str]:
    return _run(["sc", "config", name, f"start={_START_MAP[startup]}"])


def configure_service(name: str, startup: str) -> tuple[bool, str]:
    if not service_exists(name):
        return False, f"{name} nao existe"
    _run(["sc", "stop", name])
    return set_service_startup(name, startup)  # type: ignore


def get_telemetry_services() -> list[dict]:
    return [s for s in SERVICE_LIST if s.get("category") == "telemetry"]


def get_telemetry_service_names() -> list[str]:
    return [s["name"] for s in get_telemetry_services()]


def get_services_for_profile(profile: str) -> list[dict]:
    return [s for s in SERVICE_LIST if profile in s["profiles"] and not s.get("optional")]


def get_services_by_category() -> dict[str, list[dict]]:
    cats: dict[str, list[dict]] = {}
    for s in SERVICE_LIST:
        cat = s.get("category", "other")
        cats.setdefault(cat, []).append(s)
    return cats


def apply_services(service_names: list[str], startup_override: dict | None = None) -> list[str]:
    results = []
    for svc in SERVICE_LIST:
        if svc["name"] not in service_names:
            continue
        startup = (startup_override or {}).get(svc["name"], svc["startup"])
        ok, msg = configure_service(svc["name"], startup)
        results.append(f"[{'OK' if ok else 'SKIP'}] {svc['desc']} -> {startup}")
    return results


def apply_profile_services(profile: str) -> list[str]:
    return apply_services([s["name"] for s in get_services_for_profile(profile)])


def get_all_services_info() -> list[dict]:
    info = []
    for svc in SERVICE_LIST:
        info.append({
            **svc,
            "exists": service_exists(svc["name"]),
            "status": get_service_status(svc["name"]),
            "current_startup": get_service_startup(svc["name"]),
        })
    return info
