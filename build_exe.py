"""
EXEファイルビルドスクリプト
PyInstallerを使用して製品版EXEファイルを作成
"""
import os
import sys
import subprocess
from pathlib import Path

# プロジェクトルート
PROJECT_ROOT = Path(__file__).parent
GUI_SCRIPT = PROJECT_ROOT / "src" / "gui" / "vocal_change_gui.py"
BUILD_DIR = PROJECT_ROOT / "build"
DIST_DIR = PROJECT_ROOT / "dist"
SPEC_FILE = PROJECT_ROOT / "vocal_change.spec"


def check_pyinstaller():
    """PyInstallerがインストールされているかチェック"""
    try:
        import PyInstaller
        print(f"[OK] PyInstaller version: {PyInstaller.__version__}")
        return True
    except ImportError:
        print("[ERROR] PyInstaller is not installed.")
        print("        Install it with: pip install pyinstaller")
        return False


def build_exe():
    """EXEファイルをビルド"""
    print("")
    print("=" * 60)
    print("Vocal Change EXE Builder")
    print("=" * 60)
    print("")
    
    if not check_pyinstaller():
        return False
    
    if not GUI_SCRIPT.exists():
        print(f"[ERROR] GUI script not found: {GUI_SCRIPT}")
        return False
    
    print(f"[INFO] Building EXE from: {GUI_SCRIPT}")
    print(f"[INFO] Build directory: {BUILD_DIR}")
    print(f"[INFO] Dist directory: {DIST_DIR}")
    print("")
    
    # specファイルを使用してビルド（推奨）
    if SPEC_FILE.exists():
        print("[INFO] Using spec file: vocal_change.spec")
        cmd = [
            "pyinstaller",
            "--clean",
            "--noconfirm",
            str(SPEC_FILE)
        ]
    else:
        # specファイルがない場合はコマンドラインで指定
        print("[INFO] Using command-line options")
        cmd = [
            "pyinstaller",
            "--clean",
            "--noconfirm",
            "--name", "VocalChange",
            "--windowed",
            "--onefile",
            # データファイルを追加
            "--add-data", f"config{os.pathsep}config",
            "--add-data", f"src{os.pathsep}src",
            # 隠しインポート
            "--hidden-import", "customtkinter",
            "--hidden-import", "tkinterdnd2",
            "--hidden-import", "pydub",
            "--hidden-import", "librosa",
            "--hidden-import", "soundfile",
            "--hidden-import", "numpy",
            "--hidden-import", "scipy",
            "--hidden-import", "scipy.io.wavfile",
            "--hidden-import", "pydub.silence",
            "--hidden-import", "pydub.effects",
            # 除外
            "--exclude-module", "matplotlib",
            "--exclude-module", "PIL",
            "--exclude-module", "pytest",
            "--exclude-module", "IPython",
            str(GUI_SCRIPT)
        ]
    
    print("[INFO] Running PyInstaller...")
    print(f"       Command: {' '.join(cmd[:5])} ...")
    print("")
    
    try:
        result = subprocess.run(cmd, cwd=str(PROJECT_ROOT), check=True)
        print("")
        print("=" * 60)
        print("[SUCCESS] Build completed!")
        print("=" * 60)
        print(f"[INFO] EXE file location: {DIST_DIR / 'VocalChange.exe'}")
        return True
    except subprocess.CalledProcessError as e:
        print("")
        print("=" * 60)
        print("[ERROR] Build failed!")
        print("=" * 60)
        print(f"       Error: {e}")
        return False
    except Exception as e:
        print("")
        print("=" * 60)
        print("[ERROR] Unexpected error!")
        print("=" * 60)
        print(f"       Error: {e}")
        return False


if __name__ == "__main__":
    success = build_exe()
    sys.exit(0 if success else 1)
