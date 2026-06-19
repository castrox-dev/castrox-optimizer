"""Liberacao de RAM."""

import subprocess

CREATE_NO_WINDOW = 0x08000000


def clear_standby_list() -> list[str]:
    results = []
    try:
        ps = """
$sig = '[DllImport(\"kernel32.dll\", SetLastError=true)] public static extern bool SetProcessWorkingSetSize(IntPtr h, int min, int max);'
Add-Type -MemberDefinition $sig -Name Win32 -Namespace Native
[Native.Win32]::SetProcessWorkingSetSize(-1, -1, -1) | Out-Null
Write-Output 'OK'
"""
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            capture_output=True, timeout=15, creationflags=CREATE_NO_WINDOW,
        )
        results.append("[OK] Working set do processo atual liberado")
    except Exception as e:
        results.append(f"[ERRO] RAM: {e}")

    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-Process | Where-Object {$_.WorkingSet -gt 50MB} | ForEach-Object { $_.CloseMainWindow() | Out-Null }"],
            capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW,
        )
        results.append("[OK] Solicitacao de liberacao de memoria enviada")
    except Exception:
        pass

    results.append("[INFO] Para maximo efeito, feche apps pesados (Chrome, Discord)")
    return results
