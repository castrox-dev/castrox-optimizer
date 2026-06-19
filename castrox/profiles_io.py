"""Exportar e importar perfis customizados."""

import json
import os
from datetime import datetime

from castrox.config import PROFILES_DIR
from castrox.logger import log


def ensure_profiles_dir():
    os.makedirs(PROFILES_DIR, exist_ok=True)


def export_profile(name: str, tweak_ids: list[str], service_names: list[str],
                   bloatware_ids: list[str] | None = None, extra: dict | None = None) -> tuple[str, list[str]]:
    ensure_profiles_dir()
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
    path = os.path.join(PROFILES_DIR, f"{safe}.json")
    data = {
        "version": "3.0",
        "name": name,
        "exported": datetime.now().isoformat(),
        "tweak_ids": tweak_ids,
        "service_names": service_names,
        "bloatware_ids": bloatware_ids or [],
        "extra": extra or {},
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    log(f"Perfil exportado: {path}")
    return path, [f"[OK] Perfil salvo: {path}"]


def import_profile(path: str) -> tuple[dict | None, list[str]]:
    if not os.path.isfile(path):
        return None, [f"[ERRO] Arquivo nao encontrado: {path}"]
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data, [f"[OK] Perfil carregado: {data.get('name', '?')}"]


def list_profiles() -> list[str]:
    ensure_profiles_dir()
    return [os.path.join(PROFILES_DIR, f) for f in os.listdir(PROFILES_DIR) if f.endswith(".json")]
