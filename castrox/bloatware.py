"""Remocao de bloatware via winget (opcional)."""

import shutil
import subprocess

CREATE_NO_WINDOW = 0x08000000

# Apps comuns para remover - id winget
BLOATWARE = [
    ("Microsoft.3DBuilder", "3D Builder"),
    ("Microsoft.Microsoft3DViewer", "3D Viewer"),
    ("Microsoft.MixedReality.Portal", "Mixed Reality"),
    ("Microsoft.MicrosoftSolitaireCollection", "Solitaire"),
    ("Microsoft.ZuneMusic", "Groove Music"),
    ("Microsoft.ZuneVideo", "Filmes e TV"),
    ("Microsoft.GetHelp", "Get Help"),
    ("Microsoft.Getstarted", "Tips"),
    ("Microsoft.MicrosoftOfficeHub", "Office Hub"),
    ("Clipchamp.Clipchamp", "Clipchamp"),
    ("Microsoft.BingNews", "Bing News"),
    ("Microsoft.BingWeather", "Bing Weather"),
]


def winget_available() -> bool:
    return shutil.which("winget") is not None


def list_bloatware() -> list[dict]:
    items = []
    for pkg_id, name in BLOATWARE:
        installed = False
        if winget_available():
            try:
                r = subprocess.run(
                    ["winget", "list", "--id", pkg_id, "-e"],
                    capture_output=True, text=True, timeout=30, creationflags=CREATE_NO_WINDOW,
                )
                installed = pkg_id.lower() in (r.stdout or "").lower()
            except Exception:
                pass
        items.append({"id": pkg_id, "name": name, "installed": installed})
    return items


def remove_bloatware(package_ids: list[str], progress_cb=None) -> list[str]:
    if not winget_available():
        return ["[AVISO] winget nao instalado neste PC - pule esta etapa ou instale o App Installer"]

    results = []
    for i, pkg_id in enumerate(package_ids):
        if progress_cb:
            progress_cb(i / max(len(package_ids), 1), f"Removendo {pkg_id}...")
        try:
            r = subprocess.run(
                ["winget", "uninstall", "--id", pkg_id, "-e", "--silent", "--accept-source-agreements"],
                capture_output=True, text=True, timeout=120, creationflags=CREATE_NO_WINDOW,
            )
            if r.returncode == 0:
                results.append(f"[OK] Removido: {pkg_id}")
            else:
                results.append(f"[SKIP] {pkg_id} (nao instalado ou protegido)")
        except Exception as e:
            results.append(f"[ERRO] {pkg_id}: {e}")
    return results
