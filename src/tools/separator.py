"""
音源分離ツール (Demucs HTDemucs_FT)
ボーカルとインストゥルメンタルを高品質に分離
GPU対応・詳細ログ出力
"""
import sys
import os
import shutil
import subprocess
import time
from pathlib import Path

# 標準出力を即時フラッシュ
import functools
print = functools.partial(print, flush=True)

# ================= パス設定 =================
# EXE化時のパス解決対応
import sys
if getattr(sys, 'frozen', False):
    # EXE化時：実行ファイルのディレクトリをプロジェクトルートとして使用
    PROJECT_DIR = Path(sys.executable).parent
else:
    # 通常実行時
    SCRIPT_DIR = Path(__file__).parent
    PROJECT_DIR = SCRIPT_DIR.parent.parent  # vocal_change フォルダ

OUTPUT_BASE_DIR = PROJECT_DIR / "output" / "separated"
# ========================================

# GPUチェック機能をインポート
import sys
sys.path.insert(0, str(SCRIPT_DIR.parent))
from utils.gpu_utils import check_gpu

def process_file(input_path: str) -> bool:
    input_path = Path(input_path)
    
    print("")
    print("=" * 60)
    print("Audio Separator (Demucs HTDemucs_FT)")
    print("=" * 60)
    
    # GPU確認
    print("")
    print("=" * 50)
    print("[INFO] GPU/CUDA Check...")
    print("=" * 50)
    try:
        import torch
        print(f"[OK] PyTorch Version: {torch.__version__}")
    except ImportError:
        pass
    
    device, gpu_name = check_gpu()
    if device == "cuda":
        try:
            import torch
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"[OK] GPU Device: {gpu_name}")
            print(f"[OK] GPU Memory: {gpu_memory:.1f} GB")
            print(f"[OK] CUDA Version: {torch.version.cuda}")
        except:
            print(f"[OK] GPU Device: {gpu_name}")
    else:
        print("[WARN] CUDA not available. Using CPU mode.")
    
    print("")
    print("=" * 50)
    print("[INFO] File Info")
    print("=" * 50)
    print(f"[OK] Input: {input_path.name}")
    file_size_mb = input_path.stat().st_size / (1024*1024)
    print(f"[OK] File Size: {file_size_mb:.1f} MB")
    print(f"[OK] Output: {OUTPUT_BASE_DIR}")
    
    print("")
    print("=" * 50)
    print(f"[INFO] Starting separation...")
    print("=" * 50)
    print(f"       Device: {device.upper()} ({gpu_name})")
    print(f"       Model: htdemucs_ft (Fine-Tuned)")
    print(f"       Shifts: 10 (High Quality)")
    print("       This may take several minutes...")
    print("-" * 50)
    
    start_time = time.time()
    
    # Demucsコマンド
    cmd = [
        "demucs",
        "--two-stems=vocals",
        "-n", "htdemucs_ft",
        "--shifts=10",
        "--overlap=0.25",
        "-d", device,
        "-o", str(OUTPUT_BASE_DIR),
        str(input_path)
    ]
    
    print(f"[INFO] Running: demucs --two-stems=vocals ...")
    print("")
    
    try:
        # リアルタイム出力で実行
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1
        )
        
        # 出力を読み取って表示
        for line in iter(process.stdout.readline, ''):
            if line:
                print(f"       {line.rstrip()}")
        
        process.wait()
        
        if process.returncode != 0:
            elapsed_time = time.time() - start_time
            print(f"\n[ERROR] Demucs error ({elapsed_time:.1f}s)")
            print("        First run downloads the model")
            print("        Check internet connection")
            return False
            
    except FileNotFoundError:
        print("\n[ERROR] Demucs not found")
        print("        pip install demucs")
        return False

    elapsed_time = time.time() - start_time
    print("-" * 50)
    print(f"[INFO] Time: {elapsed_time:.1f}s")
    
    # ファイルの移動とリネーム
    song_name = input_path.stem
    target_dir = OUTPUT_BASE_DIR / "htdemucs_ft" / song_name
    
    src_vocal = target_dir / "vocals.wav"
    src_inst  = target_dir / "no_vocals.wav"
    
    dst_vocal = OUTPUT_BASE_DIR / f"{song_name}_vocal_HQ.wav"
    dst_inst  = OUTPUT_BASE_DIR / f"{song_name}_inst_HQ.wav"

    print("")
    print("=" * 50)
    print("[INFO] Organizing files...")
    print("=" * 50)

    if src_vocal.exists():
        shutil.move(str(src_vocal), str(dst_vocal))
        vocal_size = dst_vocal.stat().st_size / (1024*1024)
        print(f"[OK] Vocal: {dst_vocal.name} ({vocal_size:.1f} MB)")

    if src_inst.exists():
        shutil.move(str(src_inst), str(dst_inst))
        inst_size = dst_inst.stat().st_size / (1024*1024)
        print(f"[OK] Instrumental: {dst_inst.name} ({inst_size:.1f} MB)")

    # 不要フォルダのお掃除
    try:
        shutil.rmtree(OUTPUT_BASE_DIR / "htdemucs_ft")
    except Exception:
        pass
            
    print("")
    print("=" * 50)
    print("[SUCCESS] Processing completed!")
    print("=" * 50)
    print(f"Output: {OUTPUT_BASE_DIR}")
    return True

if __name__ == "__main__":
    # GUIから呼ばれた場合はインタラクティブモードをスキップ
    is_gui_mode = os.environ.get("VOCAL_CHANGE_GUI", "0") == "1"
    
    if len(sys.argv) < 2:
        print("Drag & drop a file onto the batch file.")
        if not is_gui_mode:
            input("Press Enter to exit...")
        sys.exit(1)
    
    if not OUTPUT_BASE_DIR.exists():
        OUTPUT_BASE_DIR.mkdir(parents=True)

    success = True
    for f in sys.argv[1:]:
        if Path(f).is_file():
            try:
                if not process_file(f):
                    success = False
            except Exception as e:
                print(f"\n[FATAL] Fatal error: {e}")
                import traceback
                traceback.print_exc()
                success = False
        else:
            print(f"[WARN] Skip (not a file): {f}")
    
    print("\nAll processing completed!")
    if not is_gui_mode:
        input("\nPress Enter to exit...")
    sys.exit(0 if success else 1)
