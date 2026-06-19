"""CASTROX - DEV Windows Optimizer v3"""

import os

APP_NAME = "CASTROX Optimizer"
APP_VERSION = "3.0.0"
APP_AUTHOR = "CASTROX - DEV"
APP_TAGLINE = "100% Completo - Qualquer PC"
UPDATE_CHECK_URL = "https://api.github.com/repos/castrox-dev/castrox-optimizer/releases/latest"

_DATA_ROOT = os.environ.get("ProgramData", r"C:\ProgramData")
BACKUP_DIR = os.path.join(_DATA_ROOT, "CASTROX-Backup")
LOG_DIR = os.path.join(BACKUP_DIR, "logs")
PROFILES_DIR = os.path.join(BACKUP_DIR, "profiles")
LAST_BACKUP_FILE = os.path.join(BACKUP_DIR, "last_backup.json")
HOSTS_MARKER = "# CASTROX-Optimizer Telemetry Block"
FIREWALL_RULE_PREFIX = "CASTROX-Telemetry-"

COLORS = {
    "bg": "#1e1e2e",
    "surface": "#313244",
    "surface2": "#45475a",
    "accent": "#89b4fa",
    "accent_hover": "#74c7ec",
    "success": "#a6e3a1",
    "warning": "#fab387",
    "danger": "#f38ba8",
    "text": "#cdd6f4",
    "text_dim": "#a6adc8",
    "border": "#585b70",
}

PROFILE_LABELS = {
    "light": "Leve",
    "dev": "Desenvolvedor",
    "gamer": "Gamer",
    "notebook": "Notebook / 8GB RAM",
    "aggressive": "Agressivo",
}

OPTIMIZE_MODES = {
    "privacy": "Privacidade (telemetria)",
    "performance": "Performance (servicos + limpeza)",
    "full": "Completo (tudo)",
}
