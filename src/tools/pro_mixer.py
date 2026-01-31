import os
import sys
import argparse
from typing import List, Optional
from pydub import AudioSegment, effects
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
mixer_config = config.get_mixer_config("pro")
VOL_MAIN = mixer_config.get("vol_main", 0)
VOL_CHORUS = mixer_config.get("vol_chorus", -4.0)
VOL_INST = mixer_config.get("vol_inst", -1.5)
DO_NORMALIZE = mixer_config.get("do_normalize", True)

def pro_mix_multi(vocal_files, inst_file, output_dir=None):
    """複数ボーカルファイルをプロ品質でミックス"""
    print("")
    print("=" * 50)
    print("Pro Mixer (CD Quality Multi-Vocal Mix)")
    print("=" * 50)
    print(f"[OK] Vocals: {len(vocal_files)}")
    for v in vocal_files:
        print(f"     - {os.path.basename(v)}")
    print(f"[OK] Inst: {os.path.basename(inst_file)}")
    print("-" * 50)
    print("[INFO] Loading files...")

    try:
        # インストを読み込み
        print("[INFO] Loading instrumental...")
        sound_inst = AudioSegment.from_file(inst_file)
        sound_inst = sound_inst + VOL_INST

        print("-" * 50)
        print("[INFO] Mixing...")

        # ベースはインスト
        final_mix = sound_inst

        # すべてのボーカルをオーバーレイ
        for i, vocal_path in enumerate(vocal_files):
            print(f"[INFO] Processing vocal {i+1}/{len(vocal_files)}: {os.path.basename(vocal_path)}")
            vocal = AudioSegment.from_file(vocal_path)
            # 最初のボーカルはメイン、それ以降はハモリ扱い
            if i == 0:
                vocal = vocal + VOL_MAIN
                print(f"[OK] Main: {os.path.basename(vocal_path)}")
            else:
                vocal = vocal + VOL_CHORUS
                print(f"[OK] Vocal {i+1}: {os.path.basename(vocal_path)}")
            final_mix = final_mix.overlay(vocal, position=0)
            # メモリ解放のヒント
            del vocal

        # マスタリング（音圧稼ぎ）
        if DO_NORMALIZE:
            print("[INFO] Applying normalization (mastering)...")
            final_mix = effects.normalize(final_mix)

        # 出力ファイル名を決定
        if output_dir:
            out_folder = output_dir
        else:
            out_folder = os.path.dirname(vocal_files[0])
        
        if len(vocal_files) == 1:
            out_name = "CD_Quality_Mix.wav"
        else:
            out_name = f"CD_Quality_Mix_{len(vocal_files)}vocals.wav"
        
        out_path = os.path.join(out_folder, out_name)
        
        final_mix.export(out_path, format="wav")
        
        print("-" * 50)
        print("[SUCCESS] CD quality mix completed!")
        print(f"[OK] Saved: {out_path}")
        return True

    except AudioProcessingError as e:
        print(f"\n[ERROR] Audio processing error: {e}")
        return False
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


def pro_mix(folder_path: str) -> bool:
    """旧来のフォルダ指定によるミックス（後方互換）"""
    print("")
    print("=" * 50)
    print("Pro Mixer (CD Quality 3-Track Mix)")
    print("=" * 50)
    print(f"[INFO] Studio mixing: {os.path.basename(folder_path)}")
    
    files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.wav', '.mp3', '.flac'))]
    
    file_main = None   # RVC変換後のボーカル
    file_chorus = None # ハモリ成分 (Instrumental)
    file_inst = None   # 元の伴奏

    # 自動でファイルを割り振り
    for f in files:
        fname = f.lower()
        if "inst_hq" in fname or "instrumental_hq" in fname:
            file_inst = os.path.join(folder_path, f)
        elif "(instrumental)" in fname:
            file_chorus = os.path.join(folder_path, f)
        elif "natchi" in fname or "main" in fname or "change" in fname:
            file_main = os.path.join(folder_path, f)

    # 見つからない場合の報告
    if not file_main or not file_inst:
        print("")
        print("[ERROR] Required files not found.")
        print("        Place these 3 files in the folder:")
        print("        1. RVC converted vocal (name includes 'natchi')")
        print("        2. Harmony file (name includes '(Instrumental)')")
        print("        3. Accompaniment file (name includes 'inst')")
        return False

    # ボーカルリストを作成
    vocal_files = [file_main]
    if file_chorus:
        vocal_files.append(file_chorus)
    
    return pro_mix_multi(vocal_files, file_inst, folder_path)


if __name__ == "__main__":
    # GUIから呼ばれた場合はインタラクティブモードをスキップ
    is_gui_mode = os.environ.get("VOCAL_CHANGE_GUI", "0") == "1"
    
    # 引数解析
    parser = argparse.ArgumentParser(description="Pro Mixer - CD Quality Multi-Vocal Support")
    parser.add_argument("--vocal", action="append", help="Vocal file path (can be specified multiple times)")
    parser.add_argument("--inst", help="Instrumental file path")
    parser.add_argument("folder", nargs="?", help="Folder path (legacy mode)")
    
    args = parser.parse_args()
    
    success = False
    
    if args.vocal and args.inst:
        # 新しいモード: 個別ファイル指定
        success = pro_mix_multi(args.vocal, args.inst)
    elif args.folder or (len(sys.argv) > 1 and not args.vocal):
        # 旧来のモード: フォルダ指定
        folder_path = args.folder or sys.argv[1]
        if os.path.isdir(folder_path):
            success = pro_mix(folder_path)
        else:
            print("[ERROR] Please provide a valid folder path.")
    else:
        print("Usage:")
        print("  python pro_mixer.py --vocal path1 --vocal path2 --inst path")
        print("  python pro_mixer.py <folder_path>")
    
    if not is_gui_mode:
        input("\nPress Enter to exit...")
    
    sys.exit(0 if success else 1)
