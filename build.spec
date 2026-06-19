# -*- mode: python ; coding: utf-8 -*-
import os
import customtkinter
import darkdetect

ctk_path = os.path.dirname(customtkinter.__file__)
dd_path = os.path.dirname(darkdetect.__file__)
icon_path = os.path.join(os.path.dirname(SPECPATH), 'assets', 'castrox.ico')
icon = icon_path if os.path.isfile(icon_path) else None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        (os.path.join(ctk_path), 'customtkinter'),
        (dd_path, 'darkdetect'),
    ],
    hiddenimports=[
        'darkdetect', 'psutil', 'win32api', 'win32con',
        'win32service', 'win32serviceutil', 'winreg',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CASTROX-Optimizer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    uac_admin=True,
    icon=icon,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CASTROX-Optimizer',
)
