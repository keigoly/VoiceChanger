"""
入力検証のテスト
"""
import pytest
import tempfile
import os
from pathlib import Path
from src.utils.validation import validate_audio_file, validate_folder, validate_audio_files


def test_validate_audio_file_nonexistent():
    """存在しないファイルの検証テスト"""
    is_valid, error_msg = validate_audio_file("/nonexistent/file.wav", check_content=False)
    assert not is_valid
    assert "not found" in error_msg.lower()


def test_validate_audio_file_invalid_extension(tmp_path):
    """無効な拡張子の検証テスト"""
    test_file = tmp_path / "test.txt"
    test_file.write_text("test")
    
    is_valid, error_msg = validate_audio_file(str(test_file), check_content=False)
    assert not is_valid
    assert "unsupported" in error_msg.lower() or "format" in error_msg.lower()


def test_validate_folder_nonexistent():
    """存在しないフォルダの検証テスト"""
    is_valid, error_msg = validate_folder("/nonexistent/folder")
    assert not is_valid
    assert "not found" in error_msg.lower()


def test_validate_folder_no_audio(tmp_path):
    """音声ファイルを含まないフォルダの検証テスト"""
    # 空のフォルダを作成
    test_folder = tmp_path / "empty_folder"
    test_folder.mkdir()
    
    is_valid, error_msg = validate_folder(str(test_folder), must_contain_audio=True)
    assert not is_valid
    assert "no audio" in error_msg.lower() or "not found" in error_msg.lower()


def test_validate_audio_files_empty_list():
    """空のリストの検証テスト"""
    valid_files, errors = validate_audio_files([], check_content=False)
    assert len(valid_files) == 0
    assert len(errors) == 0


def test_validate_audio_files_mixed(tmp_path):
    """混合リストの検証テスト"""
    # 有効なファイル（拡張子のみ）
    valid_file = tmp_path / "test.wav"
    valid_file.write_bytes(b"fake wav data")
    
    # 無効なファイル
    invalid_file = tmp_path / "test.txt"
    invalid_file.write_text("not audio")
    
    files = [str(valid_file), str(invalid_file)]
    valid_files, errors = validate_audio_files(files, check_content=False)
    
    assert len(valid_files) == 1
    assert len(errors) == 1
    assert str(valid_file) in valid_files
    assert str(invalid_file) in [e[0] for e in errors]
