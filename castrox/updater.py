"""Verificacao de atualizacoes."""

import json
import urllib.request

from castrox.config import APP_VERSION, UPDATE_CHECK_URL
from castrox.logger import log


def check_for_updates() -> dict:
    result = {"current": APP_VERSION, "latest": None, "url": None, "error": None}
    try:
        req = urllib.request.Request(
            UPDATE_CHECK_URL,
            headers={"User-Agent": "CASTROX-Optimizer"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode())
        tag = data.get("tag_name", "").lstrip("v")
        result["latest"] = tag
        result["url"] = data.get("html_url")
        result["has_update"] = tag and tag != APP_VERSION
    except Exception as e:
        result["error"] = str(e)
        result["has_update"] = False
        log(f"Update check falhou: {e}")
    return result
