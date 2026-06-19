"""Gerenciador completo de startup - Run keys + StartupApproved."""

import winreg

RUN_KEYS = [
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
    (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
    (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce"),
]

STARTUP_APPROVED = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run"
DISABLED_STORE = r"Software\CASTROX-Optimizer\DisabledStartup"


def list_startup_items() -> list[dict]:
    items = []
    seen = set()

    for hive, path in RUN_KEYS:
        hive_name = "HKCU" if hive == winreg.HKEY_CURRENT_USER else "HKLM"
        try:
            key = winreg.OpenKey(hive, path, 0, winreg.KEY_READ)
            i = 0
            while True:
                try:
                    name, value, _ = winreg.EnumValue(key, i)
                    key_id = f"{hive_name}:{name}"
                    if key_id in seen:
                        i += 1
                        continue
                    seen.add(key_id)
                    enabled = _is_startup_enabled(name)
                    items.append({
                        "name": name, "command": value, "hive": hive_name,
                        "path": path, "enabled": enabled, "source": "Run",
                    })
                    i += 1
                except OSError:
                    break
            winreg.CloseKey(key)
        except OSError:
            pass

    # Disabled by CASTROX
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, DISABLED_STORE, 0, winreg.KEY_READ)
        i = 0
        while True:
            try:
                name, value, _ = winreg.EnumValue(key, i)
                if name not in seen:
                    parts = value.split("|", 2)
                    items.append({
                        "name": name,
                        "command": parts[2] if len(parts) > 2 else value,
                        "hive": parts[0] if parts else "HKCU",
                        "path": parts[1] if len(parts) > 1 else RUN_KEYS[0][1],
                        "enabled": False,
                        "source": "CASTROX",
                    })
                i += 1
            except OSError:
                break
        winreg.CloseKey(key)
    except OSError:
        pass

    return items


def _is_startup_enabled(name: str) -> bool:
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, STARTUP_APPROVED, 0, winreg.KEY_READ)
        val, _ = winreg.QueryValueEx(key, name)
        winreg.CloseKey(key)
        # First byte 02 = disabled, 06 = enabled (simplified)
        if isinstance(val, bytes) and len(val) > 0:
            return val[0] != 2
    except OSError:
        pass
    return True


def _set_startup_approved(name: str, enabled: bool):
    try:
        key = winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, STARTUP_APPROVED, 0, winreg.KEY_SET_VALUE)
        # 02 disabled, 06 enabled pattern
        data = b"\x06\x00\x00\x00\x00\x00\x00\x00" if enabled else b"\x02\x00\x00\x00\x00\x00\x00\x00"
        winreg.SetValueEx(key, name, 0, winreg.REG_BINARY, data)
        winreg.CloseKey(key)
    except OSError:
        pass


def disable_startup_item(name: str, hive: str, path: str, command: str) -> tuple[bool, str]:
    root = winreg.HKEY_CURRENT_USER if hive == "HKCU" else winreg.HKEY_LOCAL_MACHINE
    try:
        key = winreg.OpenKey(root, path, 0, winreg.KEY_SET_VALUE | winreg.KEY_READ)
        winreg.DeleteValue(key, name)
        winreg.CloseKey(key)
        dkey = winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, DISABLED_STORE, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(dkey, name, 0, winreg.REG_SZ, f"{hive}|{path}|{command}")
        winreg.CloseKey(dkey)
        _set_startup_approved(name, False)
        return True, f"Desabilitado: {name}"
    except Exception as e:
        return False, str(e)


def enable_startup_item(name: str, hive: str, path: str, command: str) -> tuple[bool, str]:
    root = winreg.HKEY_CURRENT_USER if hive == "HKCU" else winreg.HKEY_LOCAL_MACHINE
    try:
        key = winreg.CreateKeyEx(root, path, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, name, 0, winreg.REG_SZ, command)
        winreg.CloseKey(key)
        try:
            dkey = winreg.OpenKey(winreg.HKEY_CURRENT_USER, DISABLED_STORE, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(dkey, name)
            winreg.CloseKey(dkey)
        except OSError:
            pass
        _set_startup_approved(name, True)
        return True, f"Habilitado: {name}"
    except Exception as e:
        return False, str(e)


def backup_startup_state() -> dict:
    return {
        "disabled": {
            item["name"]: f"{item['hive']}|{item['path']}|{item['command']}"
            for item in list_startup_items() if not item["enabled"]
        }
    }


def restore_startup_state(state: dict) -> list[str]:
    results = []
    disabled = state.get("disabled", {})
    for name, stored in disabled.items():
        parts = stored.split("|", 2)
        if len(parts) == 3:
            hive, path, cmd = parts
            ok, msg = enable_startup_item(name, hive, path, cmd)
            results.append(f"[{'OK' if ok else 'ERRO'}] Startup restore {name}")
    if not results:
        results.append("[OK] Startup: sem alteracoes")
    return results
