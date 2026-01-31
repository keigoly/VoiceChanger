import os
import sys
import logging
import time
from pathlib import Path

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

BIN_DIR = PROJECT_DIR / "bin"
MODELS_DIR = PROJECT_DIR / "models"

# FFmpegをPATHに追加
os.environ["PATH"] = str(BIN_DIR) + os.pathsep + os.environ.get("PATH", "")
# ============================================

# ================= 設定エリア =================
MODEL_NAME = "Kim_Vocal_2.onnx"
# ============================================

# GPUチェック機能をインポート
import sys
sys.path.insert(0, str(SCRIPT_DIR.parent))
from utils.gpu_utils import check_gpu

def setup_logging():
    """ロギングを設定（リアルタイム出力用）"""
    logging.basicConfig(
        level=logging.INFO,
        format='[%(asctime)s] %(levelname)s: %(message)s',
        datefmt='%H:%M:%S',
        stream=sys.stdout
    )
    logging.getLogger("audio_separator").setLevel(logging.INFO)

def check_onnx_runtime():
    """ONNXランタイムのGPUサポートを確認"""
    print("")
    print("=" * 50)
    print("[INFO] ONNX Runtime Check...")
    print("=" * 50)
    
    try:
        import onnxruntime as ort
        providers = ort.get_available_providers()
        print(f"[OK] ONNX Runtime Version: {ort.__version__}")
        print(f"[OK] Available Providers: {providers}")
        
        if 'CUDAExecutionProvider' in providers:
            print("[OK] CUDA Execution Provider available!")
            return True
        else:
            print("[WARN] CUDAExecutionProvider not found.")
            return False
    except ImportError:
        print("[WARN] ONNX Runtime not available.")
        return False

def clean_vocal(input_path):
    setup_logging()
    
    print("")
    print("=" * 60)
    print("Hamori Removal Tool (Kim_Vocal_2)")
    print("=" * 60)
    
    # システムチェック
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
    
    has_cuda_onnx = check_onnx_runtime()
    
    print("")
    print("=" * 50)
    print("[INFO] Path Check")
    print("=" * 50)
    print(f"[OK] Project: {PROJECT_DIR}")
    print(f"[OK] Models: {MODELS_DIR}")
    print(f"[OK] Bin: {BIN_DIR}")
    print(f"[OK] Input: {Path(input_path).name}")
    
    # ffmpegの存在確認
    ffmpeg_path = BIN_DIR / "ffmpeg.exe"
    if ffmpeg_path.exists():
        print(f"[OK] FFmpeg: Found")
    else:
        print(f"[ERROR] FFmpeg not found: {ffmpeg_path}")
        return False

    # モデルフォルダの確認
    if not MODELS_DIR.exists():
        print(f"[ERROR] Models folder not found: {MODELS_DIR}")
        return False
    
    model_path = MODELS_DIR / MODEL_NAME
    if model_path.exists():
        print(f"[OK] Model: {MODEL_NAME} ({model_path.stat().st_size / (1024*1024):.1f} MB)")
    else:
        print(f"[ERROR] Model file not found: {model_path}")
        return False

    input_dir = os.path.dirname(input_path)
    output_dir = os.path.join(input_dir, "cleaned_output")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"[INFO] Created output folder: cleaned_output")

    print("")
    print("=" * 50)
    print("[INFO] Starting separation process...")
    print("=" * 50)
    print(f"       Device: {device.upper()} ({gpu_name})")
    print(f"       ONNX CUDA: {'Enabled' if has_cuda_onnx else 'Disabled'}")
    print("-" * 50)
    
    start_time = time.time()
    
    try:
        from audio_separator.separator import Separator
        
        print("[INFO] Initializing Separator...")
        separator = Separator(
            log_level=logging.INFO,
            model_file_dir=str(MODELS_DIR),
            output_dir=output_dir,
            output_format="wav"
        )
        print("[OK] Separator initialized")

        print(f"[INFO] Loading model '{MODEL_NAME}'...")
        separator.load_model(model_filename=MODEL_NAME)
        print("[OK] Model loaded")

        print(f"[INFO] Processing audio file...")
        print("       This may take several minutes depending on file size")
        print("-" * 50)
        
        output_files = separator.separate(input_path)
        
        elapsed_time = time.time() - start_time
        print("-" * 50)
        print(f"[OK] Completed! (Time: {elapsed_time:.1f}s)")
        print(f"[INFO] Output: {output_dir}")
        
        target_file = None
        for f in output_files:
            file_size = Path(f).stat().st_size / (1024*1024) if Path(f).exists() else 0
            print(f"       Generated: {Path(f).name} ({file_size:.1f} MB)")
            if "(Vocals)" in f:
                target_file = f

        if target_file:
            print("")
            print("=" * 50)
            print("[SUCCESS] Processing completed!")
            print("=" * 50)
            print(f"Use '{Path(target_file).name}' for RVC.")
        
        return True
            
    except Exception as e:
        elapsed_time = time.time() - start_time
        print("")
        print("=" * 50)
        print(f"[ERROR] Error occurred ({elapsed_time:.1f}s)")
        print("=" * 50)
        print(f"       Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # 標準出力を即時フラッシュ
    import functools
    print = functools.partial(print, flush=True)
    
    # GUIから呼ばれた場合はインタラクティブモードをスキップ
    is_gui_mode = os.environ.get("VOCAL_CHANGE_GUI", "0") == "1"
    
    if len(sys.argv) > 1:
        drop_path = sys.argv[1]
        if os.path.isfile(drop_path):
            try:
                success = clean_vocal(drop_path)
                if not is_gui_mode:
                    input("\nPress Enter to exit...")
                sys.exit(0 if success else 1)
            except Exception as e:
                print(f"\n[FATAL] Fatal error: {e}")
                import traceback
                traceback.print_exc()
                if not is_gui_mode:
                    input("\nPress Enter to exit...")
                sys.exit(1)
        else:
            print("[ERROR] Please drop a file.")
            if not is_gui_mode:
                input("\nPress Enter to exit...")
            sys.exit(1)
    else:
        print("Drag & drop a file onto the batch file.")
        input("\nPress Enter to exit...")
        sys.exit(1)
