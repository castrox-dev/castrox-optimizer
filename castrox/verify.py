"""Verificacao pos-aplicacao de tweaks."""

import winreg

from castrox.registry_tweaks import TWEAK_LIST, get_reg, get_tweak_by_id, REG_TYPES


def verify_tweak(tweak_id: str) -> dict:
    t = get_tweak_by_id(tweak_id)
    if not t:
        return {"id": tweak_id, "ok": False, "msg": "tweak nao encontrado"}
    current = get_reg(t["path"], t["name"])
    expected = t["value"]
    if t.get("type") == "sz":
        ok = str(current) == str(expected)
    else:
        try:
            ok = int(current) == int(expected) if current is not None else False
        except (TypeError, ValueError):
            ok = current == expected
    return {
        "id": tweak_id,
        "desc": t["desc"],
        "ok": ok,
        "expected": expected,
        "current": current,
        "msg": "OK" if ok else f"esperado {expected}, atual {current}",
    }


def verify_tweaks(tweak_ids: list[str]) -> list[dict]:
    return [verify_tweak(tid) for tid in tweak_ids]


def verify_report(tweak_ids: list[str]) -> list[str]:
    results = []
    checks = verify_tweaks(tweak_ids)
    ok_count = sum(1 for c in checks if c["ok"])
    for c in checks:
        mark = "OK" if c["ok"] else "FALHA"
        results.append(f"[{mark}] {c['desc']}: {c['msg']}")
    results.append(f"--- Verificacao: {ok_count}/{len(checks)} aplicados corretamente")
    return results
