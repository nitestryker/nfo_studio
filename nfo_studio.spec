# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller build spec for NFO Studio.

Build a single-file executable:

    pip install pyinstaller
    pyinstaller nfo_studio.spec

Output: dist/NFOStudio.exe  (Windows)  /  dist/NFOStudio  (Linux/macOS)

Bundles the built-in templates, the demo plugin, and all runtime data
so the app runs on a machine with no Python installed.
"""

import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# ---- data files bundled into the executable --------------------------------
datas = []
datas += [("templates", "templates")]
datas += [("plugins", "plugins")]
datas += [("config/settings.json", "config")]

# pyfiglet ships its fonts as package data — bundle them or banners break
datas += collect_data_files("pyfiglet")

# ttkbootstrap themes / assets
datas += collect_data_files("ttkbootstrap")

# ---- hidden imports (dynamically imported, so PyInstaller can miss them) ----
hiddenimports = []
hiddenimports += collect_submodules("ttkbootstrap")
hiddenimports += ["PIL._tkinter_finder", "pyfiglet.fonts"]

a = Analysis(
    ["main.py"],
    pathex=[os.path.abspath(".")],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "playwright"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="NFOStudio",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # no console window; it's a GUI app
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon="assets/icon.ico",   # drop an .ico here to brand the exe
)
