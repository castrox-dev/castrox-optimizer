"""Rede e DNS."""

import subprocess

CREATE_NO_WINDOW = 0x08000000

DNS_PRESETS = {
    "cloudflare": ("1.1.1.1", "1.0.0.1"),
    "google": ("8.8.8.8", "8.8.4.4"),
    "quad9": ("9.9.9.9", "149.112.112.112"),
}


def flush_dns() -> list[str]:
    try:
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True, timeout=15, creationflags=CREATE_NO_WINDOW)
        return ["[OK] Cache DNS limpo"]
    except Exception as e:
        return [f"[ERRO] DNS: {e}"]


def set_dns(preset: str) -> list[str]:
    if preset not in DNS_PRESETS:
        return [f"[ERRO] Preset desconhecido: {preset}"]
    primary, secondary = DNS_PRESETS[preset]
    ps = f"""
$adapter = Get-NetAdapter | Where-Object Status -eq 'Up' | Select-Object -First 1
if ($adapter) {{
    Set-DnsClientServerAddress -InterfaceIndex $adapter.InterfaceIndex -ServerAddresses '{primary}','{secondary}'
    Write-Output 'OK'
}} else {{
    Write-Output 'NO_ADAPTER'
}}
"""
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            capture_output=True, text=True, timeout=30, creationflags=CREATE_NO_WINDOW,
        )
        out = (r.stdout or "").strip()
        if "OK" in out:
            return [f"[OK] DNS {preset}: {primary}, {secondary}"]
        return [f"[ERRO] Nenhum adaptador de rede ativo encontrado"]
    except Exception as e:
        return [f"[ERRO] DNS: {e}"]


def reset_dns_dhcp() -> list[str]:
    ps = """
$adapter = Get-NetAdapter | Where-Object Status -eq 'Up' | Select-Object -First 1
if ($adapter) {
    Set-DnsClientServerAddress -InterfaceIndex $adapter.InterfaceIndex -ResetServerAddresses
    Write-Output 'OK'
}
"""
    try:
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=30, creationflags=CREATE_NO_WINDOW)
        return ["[OK] DNS restaurado para automatico (DHCP)"]
    except Exception as e:
        return [f"[ERRO] {e}"]
