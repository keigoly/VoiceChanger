import os
import sys
from typing import Optional
from pydub import AudioSegment
from pydub.silence import split_on_silence

# 標準出力を即時フラッシュ
import functools
print = functools.partial(print, flush=True)

# 設定管理
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.config_manager import get_config_manager

# 設定を取得（後方互換性のためデフォルト値も保持）
config = get_config_manager()
slicer_config = config.get_dataset_slicer_config()
TARGET_SR = slicer_config.get("target_sr", 40000)
MIN_SEC = slicer_config.get("min_sec", 3.0) * 1000  # 秒からミリ秒に変換
MAX_SEC = slicer_config.get("max_sec", 10.0) * 1000  # 秒からミリ秒に変換
SILENCE_THRESH = slicer_config.get("silence_thresh", -40)
MIN_SILENCE_LEN = slicer_config.get("min_silence_len", 0.5) * 1000  # 秒からミリ秒に変換

# パス設定
from pathlib import Path
# EXE化時のパス解決対応
import sys
if getattr(sys, 'frozen', False):
    # EXE化時：実行ファイルのディレクトリをプロジェクトルートとして使用
    PROJECT_DIR = Path(sys.executable).parent
else:
    # 通常実行時
    SCRIPT_DIR = Path(__file__).parent
    PROJECT_DIR = SCRIPT_DIR.parent.parent  # vocal_change フォルダ

OUTPUT_BASE_DIR = PROJECT_DIR / "output" / "sliced"

def create_dataset(input_path: str) -> bool:
    # 入力がフォルダかどうか確認
    if not os.path.isdir(input_path):
        print(f"[ERROR] '{input_path}' is not a folder.")
        return False

    # フォルダ名を取得 (パスの末尾を取得)
    dir_name = os.path.basename(input_path.rstrip(os.sep))
    
    # 出力フォルダ名を決定 (元のフォルダ名 + _dataset)
    output_folder = f"{dir_name}_dataset"
    
    # 出力パスを作成（output/sliced内に作成）
    output_path = OUTPUT_BASE_DIR / output_folder

    if not output_path.exists():
        output_path.mkdir(parents=True)

    # 音声ファイルを検索
    files = [f for f in os.listdir(input_path) if f.lower().endswith(('.wav', '.mp3', '.flac', '.m4a'))]
    
    if not files:
        print(f"[WARN] No audio files found in '{input_path}'.")
        return False

    print("")
    print("=" * 50)
    print("Dataset Slicer (RVC Training Data)")
    print("=" * 50)
    print(f"[OK] Input folder: {dir_name}")
    print(f"[OK] Output folder: {output_folder}")
    print(f"[OK] Files found: {len(files)}")
    print("-" * 50)

    count = 1

    for file_name in files:
        file_full_path = os.path.join(input_path, file_name)
        print(f"[INFO] Processing: {file_name} ...")
        
        try:
            audio = AudioSegment.from_file(file_full_path)
            audio = audio.set_channels(1).set_frame_rate(TARGET_SR)

            chunks = split_on_silence(
                audio,
                min_silence_len=MIN_SILENCE_LEN,
                silence_thresh=SILENCE_THRESH,
                keep_silence=200
            )

            output_buffer = AudioSegment.empty()

            for chunk in chunks:
                if len(output_buffer) + len(chunk) <= MAX_SEC:
                    output_buffer += chunk
                else:
                    if len(output_buffer) >= MIN_SEC:
                        save_chunk(output_buffer, count, str(output_path), dir_name)
                        count += 1
                    output_buffer = chunk

            if len(output_buffer) >= MIN_SEC:
                save_chunk(output_buffer, count, str(output_path), dir_name)
                count += 1

        except Exception as e:
            print(f"[ERROR] Error ({file_name}): {e}")

    print("-" * 50)
    print(f"[SUCCESS] Completed! Created {count-1} files.")
    print(f"[INFO] Output: {output_path}")
    return True

def save_chunk(audio_segment, index, output_path, prefix_name):
    out_name = f"{prefix_name}_{index:03d}.wav"
    full_path = os.path.join(output_path, out_name)
    audio_segment.export(full_path, format="wav")
    print(f"       Saved: {out_name} ({len(audio_segment)/1000:.1f}s)")

if __name__ == "__main__":
    # GUIから呼ばれた場合はインタラクティブモードをスキップ
    is_gui_mode = os.environ.get("VOCAL_CHANGE_GUI", "0") == "1"
    
    if len(sys.argv) > 1:
        drop_path = sys.argv[1]
        success = create_dataset(drop_path)
        if not is_gui_mode:
            input("\nPress Enter to exit...")
        sys.exit(0 if success else 1)
    else:
        print("Drag & drop a folder onto the batch file.")
        if not is_gui_mode:
            input("Press Enter to exit...")
        sys.exit(1)
