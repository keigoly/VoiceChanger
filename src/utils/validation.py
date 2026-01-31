"""
入力検証モジュール
ファイル形式、サイズ、音声ファイルの有効性チェック
"""
import os
from pathlib import Path
from typing import List, Tuple, Optional
from .exceptions import FileValidationError, InvalidInputError
from .config_manager import get_config_manager


def validate_audio_file(file_path: str, check_content: bool = True) -> Tuple[bool, Optional[str]]:
    """
    音声ファイルを検証
    
    Args:
        file_path: ファイルパス
        check_content: ファイル内容をチェックするか（librosaで読み込みテスト）
    
    Returns:
        Tuple[有効かどうか, エラーメッセージ]
    """
    config = get_config_manager()
    audio_config = config.get_audio_config()
    
    # ファイル存在チェック
    if not os.path.exists(file_path):
        return False, f"File not found: {file_path}"
    
    # ファイルかどうかチェック
    if not os.path.isfile(file_path):
        return False, f"Not a file: {file_path}"
    
    # ファイル拡張子チェック
    ext = Path(file_path).suffix.lower()
    supported_formats = audio_config.get("supported_formats", [".wav", ".mp3", ".flac", ".m4a", ".ogg", ".wma"])
    if ext not in supported_formats:
        return False, f"Unsupported file format: {ext}. Supported: {', '.join(supported_formats)}"
    
    # ファイルサイズチェック
    max_size_mb = audio_config.get("max_file_size_mb", 500)
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if file_size_mb > max_size_mb:
        return False, f"File too large: {file_size_mb:.1f}MB (max: {max_size_mb}MB)"
    
    # ファイル内容チェック（オプション）
    if check_content:
        try:
            import librosa
            # 読み込みテスト（メタデータのみ）
            librosa.get_duration(path=file_path)
        except Exception as e:
            return False, f"Invalid audio file: {str(e)}"
    
    return True, None


def validate_audio_files(file_paths: List[str], check_content: bool = True) -> Tuple[List[str], List[Tuple[str, str]]]:
    """
    複数の音声ファイルを検証
    
    Args:
        file_paths: ファイルパスのリスト
        check_content: ファイル内容をチェックするか
    
    Returns:
        Tuple[有効なファイルリスト, [(ファイルパス, エラーメッセージ), ...]]
    """
    valid_files = []
    errors = []
    
    for file_path in file_paths:
        is_valid, error_msg = validate_audio_file(file_path, check_content)
        if is_valid:
            valid_files.append(file_path)
        else:
            errors.append((file_path, error_msg))
    
    return valid_files, errors


def validate_folder(folder_path: str, must_contain_audio: bool = True) -> Tuple[bool, Optional[str]]:
    """
    フォルダを検証
    
    Args:
        folder_path: フォルダパス
        must_contain_audio: 音声ファイルを含む必要があるか
    
    Returns:
        Tuple[有効かどうか, エラーメッセージ]
    """
    if not os.path.exists(folder_path):
        return False, f"Folder not found: {folder_path}"
    
    if not os.path.isdir(folder_path):
        return False, f"Not a directory: {folder_path}"
    
    if must_contain_audio:
        config = get_config_manager()
        audio_config = config.get_audio_config()
        supported_formats = audio_config.get("supported_formats", [".wav", ".mp3", ".flac", ".m4a", ".ogg", ".wma"])
        
        files = os.listdir(folder_path)
        audio_files = [f for f in files if Path(f).suffix.lower() in supported_formats]
        
        if not audio_files:
            return False, f"No audio files found in folder: {folder_path}"
    
    return True, None
