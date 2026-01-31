"""
ツール実行モジュール
EXE化時と通常実行時の両方に対応したツール実行ラッパー
"""
import os
import sys
import subprocess
import threading
import queue
import io
from pathlib import Path
from typing import Optional, List, Callable


def run_tool_direct(script_name: str, args: List[str], output_queue: queue.Queue, 
                   tools_dir: Path) -> int:
    """
    ツールスクリプトを直接インポートして実行（EXE化時対応）
    
    Args:
        script_name: スクリプト名（例: "separator.py"）
        args: コマンドライン引数
        output_queue: 出力キュー
        tools_dir: ツールディレクトリ
    
    Returns:
        終了コード（0=成功、1=失敗）
    """
    # 標準出力をリダイレクトしてキューに送信
    class QueueWriter:
        def __init__(self, queue):
            self.queue = queue
            self.buffer = ""
        
        def write(self, text):
            self.buffer += text
            while "\n" in self.buffer:
                line, self.buffer = self.buffer.split("\n", 1)
                self.queue.put(line)
        
        def flush(self):
            if self.buffer:
                self.queue.put(self.buffer)
                self.buffer = ""
    
    try:
        # 標準出力をリダイレクト
        old_stdout = sys.stdout
        queue_writer = QueueWriter(output_queue)
        sys.stdout = queue_writer
        
        try:
            # スクリプト名からモジュール名を取得
            module_name = script_name.replace(".py", "")
            
            # sys.pathに追加
            sys.path.insert(0, str(tools_dir))
            
            # モジュールをインポート
            if script_name == "separator.py":
                from separator import process_file
                if len(args) >= 1:
                    success = process_file(args[0])
                    sys.stdout.flush()
                    sys.stdout = old_stdout
                    return 0 if success else 1
            elif script_name == "vocal_cleaner.py":
                from vocal_cleaner import clean_vocal
                if len(args) >= 1:
                    success = clean_vocal(args[0])
                    sys.stdout.flush()
                    sys.stdout = old_stdout
                    return 0 if success else 1
            elif script_name == "dataset_slicer.py":
                from dataset_slicer import create_dataset
                if len(args) >= 1:
                    success = create_dataset(args[0])
                    sys.stdout.flush()
                    sys.stdout = old_stdout
                    return 0 if success else 1
            elif script_name == "simple_mixer.py":
                import argparse
                from simple_mixer import mix_audio_multi, mix_audio
                
                # 引数を解析
                parser = argparse.ArgumentParser()
                parser.add_argument("--vocal", action="append")
                parser.add_argument("--inst")
                parser.add_argument("folder", nargs="?")
                
                parsed_args, remaining = parser.parse_known_args(args)
                
                if parsed_args.vocal and parsed_args.inst:
                    success = mix_audio_multi(parsed_args.vocal, parsed_args.inst)
                elif parsed_args.folder or remaining:
                    folder_path = parsed_args.folder or remaining[0] if remaining else None
                    if folder_path and os.path.isdir(folder_path):
                        success = mix_audio(folder_path)
                    else:
                        output_queue.put("[ERROR] Invalid folder path")
                        sys.stdout.flush()
                        sys.stdout = old_stdout
                        return 1
                else:
                    output_queue.put("[ERROR] Invalid arguments")
                    sys.stdout.flush()
                    sys.stdout = old_stdout
                    return 1
                
                sys.stdout.flush()
                sys.stdout = old_stdout
                return 0 if success else 1
            elif script_name == "pro_mixer.py":
                import argparse
                from pro_mixer import pro_mix_multi, pro_mix
                
                # 引数を解析
                parser = argparse.ArgumentParser()
                parser.add_argument("--vocal", action="append")
                parser.add_argument("--inst")
                parser.add_argument("folder", nargs="?")
                
                parsed_args, remaining = parser.parse_known_args(args)
                
                if parsed_args.vocal and parsed_args.inst:
                    success = pro_mix_multi(parsed_args.vocal, parsed_args.inst)
                elif parsed_args.folder or remaining:
                    folder_path = parsed_args.folder or remaining[0] if remaining else None
                    if folder_path and os.path.isdir(folder_path):
                        success = pro_mix(folder_path)
                    else:
                        output_queue.put("[ERROR] Invalid folder path")
                        sys.stdout.flush()
                        sys.stdout = old_stdout
                        return 1
                else:
                    output_queue.put("[ERROR] Invalid arguments")
                    sys.stdout.flush()
                    sys.stdout = old_stdout
                    return 1
                
                sys.stdout.flush()
                sys.stdout = old_stdout
                return 0 if success else 1
            else:
                output_queue.put(f"[ERROR] Unknown script: {script_name}")
                sys.stdout.flush()
                sys.stdout = old_stdout
                return 1
        finally:
            sys.stdout = old_stdout
            
    except Exception as e:
        output_queue.put(f"[ERROR] {e}")
        import traceback
        output_queue.put(traceback.format_exc())
        return 1


def run_tool_subprocess(script_path: Path, args: List[str], output_queue: queue.Queue) -> subprocess.Popen:
    """
    ツールスクリプトをsubprocessで実行（通常実行時）
    
    Args:
        script_path: スクリプトのパス
        args: コマンドライン引数
        output_queue: 出力キュー
    
    Returns:
        subprocess.Popenオブジェクト
    """
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    env["VOCAL_CHANGE_GUI"] = "1"
    
    cmd = [sys.executable, "-u", str(script_path)] + args
    
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        cwd=str(script_path.parent),
        encoding="utf-8",
        errors="replace",
        env=env,
        bufsize=1
    )
    
    return process
