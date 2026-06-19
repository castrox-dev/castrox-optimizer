"""Registry tweaks com IDs, perfis e risco."""

import winreg
from typing import Any

_ALL = ["light", "dev", "gamer", "notebook", "aggressive"]
_TELEMETRY_PROFILES = _ALL  # telemetria em todos os perfis

# id, path, name, value, type, desc, profiles, risk, category
TWEAK_LIST: list[dict] = [
    # ---- TELEMETRIA / PRIVACIDADE ----
    {"id": "tel_allow_lkm", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection", "name": "AllowTelemetry", "value": 0, "type": "dword", "desc": "Telemetria nivel 0 (Policies)", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_allow_lk", "path": r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\DataCollection", "name": "AllowTelemetry", "value": 0, "type": "dword", "desc": "Telemetria off (DataCollection)", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_allow_wow", "path": r"HKLM\SOFTWARE\Wow6432Node\Microsoft\Windows\CurrentVersion\Policies\DataCollection", "name": "AllowTelemetry", "value": 0, "type": "dword", "desc": "Telemetria off (WOW64)", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_no_feedback", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection", "name": "DoNotShowFeedbackNotifications", "value": 1, "type": "dword", "desc": "Notificacoes feedback off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_no_onesettings", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection", "name": "DisableOneSettingsDownloads", "value": 1, "type": "dword", "desc": "OneSettings downloads off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_no_auth_proxy", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection", "name": "DisableEnterpriseAuthProxy", "value": 1, "type": "dword", "desc": "Proxy telemetria off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_no_devname", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection", "name": "AllowDeviceNameInTelemetry", "value": 0, "type": "dword", "desc": "Nome dispositivo em telemetria off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_limit_logs", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection", "name": "LimitDiagnosticLogCollection", "value": 1, "type": "dword", "desc": "Limitar logs diagnosticos", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_limit_dump", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection", "name": "LimitDumpCollection", "value": 1, "type": "dword", "desc": "Limitar dump collection", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_tailored", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Privacy", "name": "TailoredExperiencesWithDiagnosticDataEnabled", "value": 0, "type": "dword", "desc": "Experiencias personalizadas off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_siuf", "path": r"HKCU\Software\Microsoft\Siuf\Rules", "name": "NumberOfSIUFInPeriod", "value": 0, "type": "dword", "desc": "Feedback Windows off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_ink", "path": r"HKCU\Software\Microsoft\InputPersonalization", "name": "RestrictImplicitInkCollection", "value": 1, "type": "dword", "desc": "Coleta ink off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_text", "path": r"HKCU\Software\Microsoft\InputPersonalization", "name": "RestrictImplicitTextCollection", "value": 1, "type": "dword", "desc": "Coleta texto off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_speech", "path": r"HKCU\Software\Microsoft\Speech_OneCore\Settings", "name": "OnlineSpeechPrivacy", "value": 0, "type": "dword", "desc": "Speech online off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_activity_pub", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\System", "name": "PublishUserActivities", "value": 0, "type": "dword", "desc": "Activity History publicar off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_activity_up", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\System", "name": "UploadUserActivities", "value": 0, "type": "dword", "desc": "Activity History upload off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_track_progs", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "name": "Start_TrackProgs", "value": 0, "type": "dword", "desc": "Rastrear programas iniciados off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_track_docs", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "name": "Start_TrackDocs", "value": 0, "type": "dword", "desc": "Rastrear documentos off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_ait", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\AppCompat", "name": "AITEnable", "value": 0, "type": "dword", "desc": "Application Telemetry off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_inventory", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\AppCompat", "name": "DisableInventory", "value": 1, "type": "dword", "desc": "Inventory Collector off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_cortana", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\Windows Search", "name": "AllowCortana", "value": 0, "type": "dword", "desc": "Cortana off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_cloud_content", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\CloudContent", "name": "DisableWindowsConsumerFeatures", "value": 1, "type": "dword", "desc": "Consumer features off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_feeds", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\Windows Feeds", "name": "EnableFeeds", "value": 0, "type": "dword", "desc": "Windows Feeds off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_ads", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\AdvertisingInfo", "name": "Enabled", "value": 0, "type": "dword", "desc": "ID publicidade off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_suggest", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "name": "SubscribedContent-338389Enabled", "value": 0, "type": "dword", "desc": "Sugestoes Windows off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_soft", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "name": "SoftLandingEnabled", "value": 0, "type": "dword", "desc": "Soft landing off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_tips", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "name": "SystemPaneSuggestionsEnabled", "value": 0, "type": "dword", "desc": "Dicas painel off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_tips2", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "name": "SubscribedContent-310093Enabled", "value": 0, "type": "dword", "desc": "Dicas e sugestoes off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_silent_apps", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "name": "SilentInstalledAppsEnabled", "value": 0, "type": "dword", "desc": "Apps silenciosos off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_content", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "name": "ContentDeliveryAllowed", "value": 0, "type": "dword", "desc": "Content Delivery off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_spotlight", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "name": "SubscribedContent-353694Enabled", "value": 0, "type": "dword", "desc": "Windows Spotlight off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_spotlight2", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "name": "SubscribedContent-353696Enabled", "value": 0, "type": "dword", "desc": "Sugestoes Spotlight off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_bing", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Search", "name": "BingSearchEnabled", "value": 0, "type": "dword", "desc": "Busca Bing off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_cortana_user", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Search", "name": "CortanaConsent", "value": 0, "type": "dword", "desc": "Cortana consent off", "profiles": _TELEMETRY_PROFILES, "risk": "low", "category": "telemetry"},
    {"id": "tel_location", "path": r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\location", "name": "Value", "value": "Deny", "type": "sz", "desc": "Localizacao negada", "profiles": _TELEMETRY_PROFILES, "risk": "medium", "category": "telemetry"},
    {"id": "tel_cam", "path": r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\webcam", "name": "Value", "value": "Deny", "type": "sz", "desc": "Camera negada (sistema)", "profiles": ["aggressive"], "risk": "high", "category": "telemetry"},
    {"id": "tel_mic", "path": r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\microphone", "name": "Value", "value": "Deny", "type": "sz", "desc": "Microfone negado (sistema)", "profiles": ["aggressive"], "risk": "high", "category": "telemetry"},

    # ---- PERFORMANCE ----
    {"id": "prio_fg", "path": r"HKLM\SYSTEM\CurrentControlSet\Control\PriorityControl", "name": "Win32PrioritySeparation", "value": 38, "type": "dword", "desc": "Prioridade apps em primeiro plano", "profiles": ["dev", "gamer", "notebook", "aggressive"], "risk": "low", "category": "performance"},
    {"id": "long_paths", "path": r"HKLM\SYSTEM\CurrentControlSet\Control\FileSystem", "name": "LongPathsEnabled", "value": 1, "type": "dword", "desc": "Caminhos longos", "profiles": ["dev", "aggressive"], "risk": "low", "category": "performance"},
    {"id": "visual_perf", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects", "name": "VisualFXSetting", "value": 2, "type": "dword", "desc": "Efeitos visuais: performance", "profiles": ["notebook", "aggressive"], "risk": "low", "category": "performance"},
    {"id": "no_transparency", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize", "name": "EnableTransparency", "value": 0, "type": "dword", "desc": "Transparencia off", "profiles": ["notebook", "aggressive"], "risk": "low", "category": "visual"},
    {"id": "no_animate", "path": r"HKCU\Control Panel\Desktop\WindowMetrics", "name": "MinAnimate", "value": "0", "type": "sz", "desc": "Animacoes janela off", "profiles": ["notebook", "aggressive"], "risk": "low", "category": "visual"},
    {"id": "no_widgets", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "name": "TaskbarDa", "value": 0, "type": "dword", "desc": "Widgets off", "profiles": _ALL, "risk": "low", "category": "visual"},
    {"id": "no_taskview", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "name": "ShowTaskViewButton", "value": 0, "type": "dword", "desc": "Task View oculto", "profiles": ["notebook", "aggressive"], "risk": "low", "category": "visual"},
    {"id": "no_dvr", "path": r"HKCU\System\GameConfigStore", "name": "GameDVR_Enabled", "value": 0, "type": "dword", "desc": "Game DVR off", "profiles": ["dev", "notebook", "aggressive"], "risk": "low", "category": "performance"},
    {"id": "game_mode", "path": r"HKCU\Software\Microsoft\GameBar", "name": "AutoGameModeEnabled", "value": 1, "type": "dword", "desc": "Game Mode on", "profiles": ["gamer"], "risk": "low", "category": "performance"},
    {"id": "bg_apps", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications", "name": "GlobalUserDisabled", "value": 1, "type": "dword", "desc": "Apps segundo plano off", "profiles": ["notebook", "aggressive"], "risk": "medium", "category": "performance"},
    {"id": "dark_theme", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize", "name": "AppsUseLightTheme", "value": 0, "type": "dword", "desc": "Tema escuro apps", "profiles": ["dev", "notebook", "aggressive"], "risk": "low", "category": "visual"},
    {"id": "dark_system", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize", "name": "SystemUsesLightTheme", "value": 0, "type": "dword", "desc": "Tema escuro sistema", "profiles": ["dev", "notebook", "aggressive"], "risk": "low", "category": "visual"},

    # ---- DEV ----
    {"id": "dev_mode", "path": r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock", "name": "AllowDevelopmentWithoutDevLicense", "value": 1, "type": "dword", "desc": "Modo desenvolvedor", "profiles": ["dev", "aggressive"], "risk": "low", "category": "dev"},
    {"id": "show_ext", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "name": "HideFileExt", "value": 0, "type": "dword", "desc": "Mostrar extensoes", "profiles": ["dev"], "risk": "low", "category": "dev"},
    {"id": "show_hidden", "path": r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "name": "Hidden", "value": 1, "type": "dword", "desc": "Arquivos ocultos visiveis", "profiles": ["dev"], "risk": "low", "category": "dev"},

    # ---- REDE ----
    {"id": "delivery_opt", "path": r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\DeliveryOptimization\Config", "name": "DODownloadMode", "value": 0, "type": "dword", "desc": "Delivery Optimization HTTP only", "profiles": ["notebook", "aggressive"], "risk": "low", "category": "network"},
    {"id": "p2p_off", "path": r"HKLM\SOFTWARE\Policies\Microsoft\Windows\P2P\P2P", "name": "Disabled", "value": 1, "type": "dword", "desc": "P2P updates off", "profiles": ["notebook", "aggressive"], "risk": "low", "category": "network"},
]

_REG_TYPES = {"dword": winreg.REG_DWORD, "sz": winreg.REG_SZ}
REG_TYPES = _REG_TYPES


def _split_path(path: str):
    mapping = {"HKLM": winreg.HKEY_LOCAL_MACHINE, "HKCU": winreg.HKEY_CURRENT_USER, "HKCR": winreg.HKEY_CLASSES_ROOT}
    parts = path.split("\\", 1)
    return mapping.get(parts[0], winreg.HKEY_CURRENT_USER), parts[1] if len(parts) > 1 else ""


def set_reg(path: str, name: str, value: Any, reg_type: int = winreg.REG_DWORD) -> tuple[bool, str]:
    try:
        root, subkey = _split_path(path)
        key = winreg.CreateKeyEx(root, subkey, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, name, 0, reg_type, value)
        winreg.CloseKey(key)
        return True, "OK"
    except Exception as e:
        return False, str(e)


def get_reg(path: str, name: str, default=None):
    try:
        root, subkey = _split_path(path)
        key = winreg.OpenKey(root, subkey, 0, winreg.KEY_READ)
        val, _ = winreg.QueryValueEx(key, name)
        winreg.CloseKey(key)
        return val
    except Exception:
        return default


def get_tweak_by_id(tweak_id: str) -> dict | None:
    for t in TWEAK_LIST:
        if t["id"] == tweak_id:
            return t
    return None


def get_telemetry_tweaks() -> list[dict]:
    return [t for t in TWEAK_LIST if t.get("category") == "telemetry"]


def get_telemetry_tweak_ids() -> list[str]:
    return [t["id"] for t in get_telemetry_tweaks()]


def get_tweaks_for_profile(profile: str) -> list[dict]:
    return [t for t in TWEAK_LIST if profile in t["profiles"]]


def get_tweaks_by_category() -> dict[str, list[dict]]:
    cats: dict[str, list[dict]] = {
        "telemetry": [],
        "performance": [],
        "privacy": [],
        "visual": [],
        "dev": [],
        "network": [],
    }
    for t in TWEAK_LIST:
        cat = t.get("category", "performance")
        if cat in cats:
            cats[cat].append(t)
        elif cat == "telemetry":
            cats["telemetry"].append(t)
        else:
            cats["performance"].append(t)
    return cats


def apply_tweak(tweak: dict) -> tuple[bool, str]:
    reg_type = _REG_TYPES.get(tweak.get("type", "dword"), winreg.REG_DWORD)
    ok, msg = set_reg(tweak["path"], tweak["name"], tweak["value"], reg_type)
    return ok, tweak["desc"] if ok else f"{tweak['desc']}: {msg}"


def apply_tweaks(tweak_ids: list[str]) -> list[str]:
    results = []
    for tid in tweak_ids:
        t = get_tweak_by_id(tid)
        if not t:
            continue
        ok, msg = apply_tweak(t)
        results.append(f"[{'OK' if ok else 'ERRO'}] {msg}")
    return results


def apply_profile_tweaks(profile: str) -> list[str]:
    return apply_tweaks([t["id"] for t in get_tweaks_for_profile(profile)])


WIN11_ONLY = {"tel_feeds", "no_widgets"}


def filter_for_os(tweak_ids: list[str], is_win11: bool) -> list[str]:
    if is_win11:
        return tweak_ids
    return [tid for tid in tweak_ids if tid not in WIN11_ONLY]
