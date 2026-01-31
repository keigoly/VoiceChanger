# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Vocal Change
製品版EXEファイルのビルド設定
"""

import os
from pathlib import Path

# PyInstallerの必要なクラスと変数をインポート
from PyInstaller.building.build_main import Analysis, PYZ, EXE
from PyInstaller.building.api import COLLECT

# ブロック暗号化（使用しない場合はNone）
block_cipher = None

# プロジェクトルート
project_root = Path(SPECPATH)
gui_script = project_root / "src" / "gui" / "vocal_change_gui.py"

# データファイル（設定ファイル、ソースコードなど）
datas = [
    (str(project_root / "config"), "config"),
    (str(project_root / "src"), "src"),
]

# tool_runnerモジュールを隠しインポートに追加
if "tool_runner" not in hiddenimports:
    hiddenimports.append("tool_runner")

# バイナリファイル（必要に応じて）
binaries = []

# 隠しインポート（動的にインポートされるモジュール）
hiddenimports = [
    "customtkinter",
    "tkinterdnd2",
    "pydub",
    "librosa",
    "soundfile",
    "numpy",
    "scipy",
    "scipy.io.wavfile",
    "scipy.signal",
    "pydub.silence",
    "pydub.effects",
    "librosa.core",
    "librosa.util",
    "soundfile",
    "numpy.core._methods",
    "numpy.lib.format",
]

# 除外モジュール（サイズ削減のため）
excludes = [
    "matplotlib",
    "PIL",
    "pytest",
    "IPython",
    "jupyter",
    "notebook",
    "tornado",
    "zmq",
    "pandas",
    "tensorflow",
    "torch",  # RVCは別途必要なので、必要に応じて含める
]

a = Analysis(
    [str(gui_script)],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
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
    name="VocalChange",
    debug=False,  # デバッグモード無効
    bootloader_ignore_signals=False,
    strip=False,  # シンボル情報を保持（必要に応じてTrueに）
    upx=True,  # UPX圧縮を使用（サイズ削減）
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # 一時的にコンソールを表示（デバッグ用）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # アイコンファイルのパス（.ico形式）
    version_file=str(project_root / "version_info.txt") if (project_root / "version_info.txt").exists() else None,  # バージョン情報ファイル
)
