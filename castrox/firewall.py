"""Firewall anti-telemetria."""

import subprocess

from castrox.config import FIREWALL_RULE_PREFIX
from castrox.logger import log

CREATE_NO_WINDOW = 0x08000000

TELEMETRY_DOMAINS = [
    "vortex.data.microsoft.com",
    "vortex-win.data.microsoft.com",
    "telecommand.telemetry.microsoft.com",
    "oca.telemetry.microsoft.com",
    "sqm.telemetry.microsoft.com",
    "watson.telemetry.microsoft.com",
    "settings-win.data.microsoft.com",
    "df.telemetry.microsoft.com",
]


def _run(cmd: list[str]) -> tuple[bool, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, creationflags=CREATE_NO_WINDOW)
        return r.returncode == 0, (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return False, str(e)


def add_firewall_rules() -> list[str]:
    results = []
    for domain in TELEMETRY_DOMAINS:
        name = f"{FIREWALL_RULE_PREFIX}{domain.replace('.', '-')[:40]}"
        ok, _ = _run([
            "netsh", "advfirewall", "firewall", "add", "rule",
            f"name={name}", "dir=out", "action=block",
            f"remoteip={domain}", "enable=yes", "profile=any",
        ])
        if ok:
            results.append(f"[OK] Firewall: {domain}")
        else:
            # fallback outbound program block not needed per domain
            results.append(f"[SKIP] Firewall: {domain}")
    log("Firewall rules aplicadas")
    return results


def remove_firewall_rules() -> list[str]:
    results = []
    ok, out = _run(["netsh", "advfirewall", "firewall", "show", "rule", "name=all"])
    if not ok:
        return ["[SKIP] Nao foi possivel listar regras firewall"]
    for line in out.splitlines():
        if FIREWALL_RULE_PREFIX in line:
            # parse rule name
            parts = line.split(":")
            if len(parts) >= 2:
                name = parts[-1].strip()
                _run(["netsh", "advfirewall", "firewall", "delete", "rule", f"name={name}"])
                results.append(f"[OK] Removida regra: {name}")
    if not results:
        results.append("[OK] Nenhuma regra CASTROX no firewall")
    return results


def list_castrox_rules() -> list[str]:
    ok, out = _run(["netsh", "advfirewall", "firewall", "show", "rule", "name=all"])
    if not ok:
        return []
    return [l.strip() for l in out.splitlines() if FIREWALL_RULE_PREFIX in l]
