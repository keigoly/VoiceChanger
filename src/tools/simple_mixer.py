import os
import sys
import argparse
from typing import List, Optional
from pydub import AudioSegment
from pathlib import Path

# 標準出力を即時フラッシュ
import functools
print = functools.partial(print, flush=True)

# 設定管理
sys.path.insert(0, str(Path(__file__).parent.parent))
from utils.config_manager import get_config_manager
from utils.exceptions import AudioProcessingError, InvalidInputError

# 設定を取得（後方互換性のためデフォルト値も保持）
config = get_config_manager()
mixer_config = config.get_mixer_config("simple")
VOCAL_GAIN = mixer_config.get("vocal_gain", 0)
INST_GAIN = mixer_config.get("inst_gain", -2.5)

def mix_audio_multi(vocal_files, inst_file, output_dir=None):
    """複数ボーカルファイルをインストにミックス"""
    print("")
    print("=" * 50)
    print("Simple Mixer (Multi-Vocal Mix)")
    print("=" * 50)
    print(f"[OK] Vocals: {len(vocal_files)}")
    for v in vocal_files:
        print(f"     - {os.path.basename(v)}")
    print(f"[OK] Inst: {os.path.basename(inst_file)}")
    print("-" * 50)
    print("[INFO] Mixing... (this takes a few seconds)")

    try:
        # インストを読み込み
        print("[INFO] Loading instrumental...")
        inst = AudioSegment.from_file(inst_file)
        inst = inst + INST_GAIN

        # すべてのボーカルをオーバーレイ
        mixed = inst
        for i, vocal_path in enumerate(vocal_files, 1):
            print(f"[INFO] Loading vocal {i}/{len(vocal_files)}...")
            vocal = AudioSegment.from_file(vocal_path)
            vocal = vocal + VOCAL_GAIN
            mixed = mixed.overlay(vocal, position=0)
            # メモリ解放のヒント
            del vocal
        
        print("[INFO] Mixing audio...")

        # 出力ファイル名を決定
        if output_dir:
            out_folder = output_dir
        else:
            out_folder = os.path.dirname(vocal_files[0])
        
        # ファイル名にボーカル数を含める
        if len(vocal_files) == 1:
            output_filename = "Complete_Mix.wav"
        else:
            output_filename = f"Complete_Mix_{len(vocal_files)}vocals.wav"
        
        output_path = os.path.join(out_folder, output_filename)

        # WAV形式で保存
        mixed.export(output_path, format="wav")
        
        print("-" * 50)
        print(f"[SUCCESS] Mix completed!")
        print(f"[OK] Saved: {output_path}")
        return True

    except AudioProcessingError as e:
        print(f"\n[ERROR] Audio processing error: {e}")
        return False
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


def mix_audio(folder_path: str) -> bool:
    """旧来のフォルダ指定によるミックス（後方互換）"""
    print("")
    print("=" * 50)
    print("Simple Mixer (2-Track Mix)")
    print("=" * 50)
    print(f"[OK] Folder: {folder_path}")
    
    # ファイルを探す
    files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.wav', '.mp3', '.flac'))]
    
    vocal_file = None
    inst_file = None

    # ファイル名からボーカルとインストを自動判別
    for f in files:
        fname = f.lower()
        if "vocal" in fname or "natchi" in fname or "voice" in fname or "ver" in fname:
            vocal_file = os.path.join(folder_path, f)
        elif "inst" in fname or "no_vocal" in fname or "instrumental" in fname:
            inst_file = os.path.join(folder_path, f)
            
    # 見つからなかった場合のエラー処理
    if not vocal_file or not inst_file:
        print("")
        print("[ERROR] Could not identify files correctly.")
        print("        Include these words in filenames:")
        print("        - Vocal: 'vocal', 'natchi', 'voice'")
        print("        - Inst: 'inst'")
        detected_vocal = os.path.basename(vocal_file) if vocal_file else 'None'
        detected_inst = os.path.basename(inst_file) if inst_file else 'None'
        print(f"        Detected - Vocal: {detected_vocal}, Inst: {detected_inst}")
        return False

    return mix_audio_multi([vocal_file], inst_file, folder_path)


if __name__ == "__main__":
    # GUIから呼ばれた場合はインタラクティブモードをスキップ
    is_gui_mode = os.environ.get("VOCAL_CHANGE_GUI", "0") == "1"
    
    # 引数解析
    parser = argparse.ArgumentParser(description="Simple Mixer - Multi-Vocal Support")
    parser.add_argument("--vocal", action="append", help="Vocal file path (can be specified multiple times)")
    parser.add_argument("--inst", help="Instrumental file path")
    parser.add_argument("folder", nargs="?", help="Folder path (legacy mode)")
    
    args = parser.parse_args()
    
    success = False
    
    if args.vocal and args.inst:
        # 新しいモード: 個別ファイル指定
        success = mix_audio_multi(args.vocal, args.inst)
    elif args.folder or (len(sys.argv) > 1 and not args.vocal):
        # 旧来のモード: フォルダ指定
        folder_path = args.folder or sys.argv[1]
        if os.path.isdir(folder_path):
            success = mix_audio(folder_path)
        else:
            print("[ERROR] Please provide a valid folder path.")
    else:
        print("Usage:")
        print("  python simple_mixer.py --vocal path1 --vocal path2 --inst path")
        print("  python simple_mixer.py <folder_path>")
    
    if not is_gui_mode:
        input("\nPress Enter to exit...")
    
    sys.exit(0 if success else 1)
