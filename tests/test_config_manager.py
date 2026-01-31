"""
設定管理のテスト
"""
import pytest
import json
import tempfile
from pathlib import Path
from src.utils.config_manager import ConfigManager


def test_config_manager_default():
    """デフォルト設定の読み込みテスト"""
    config = ConfigManager()
    # 設定ファイルが存在しない場合でもエラーにならない
    assert config is not None


def test_config_manager_custom_file():
    """カスタム設定ファイルの読み込みテスト"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        test_config = {
            "mixer": {
                "simple": {
                    "vocal_gain": 1.0,
                    "inst_gain": -3.0
                }
            }
        }
        json.dump(test_config, f)
        config_path = Path(f.name)
    
    try:
        config = ConfigManager(config_path)
        mixer_config = config.get_mixer_config("simple")
        assert mixer_config["vocal_gain"] == 1.0
        assert mixer_config["inst_gain"] == -3.0
    finally:
        config_path.unlink()


def test_config_manager_get():
    """設定値取得のテスト"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        test_config = {
            "mixer": {
                "simple": {
                    "vocal_gain": 2.0
                }
            }
        }
        json.dump(test_config, f)
        config_path = Path(f.name)
    
    try:
        config = ConfigManager(config_path)
        value = config.get("mixer.simple.vocal_gain", default=0)
        assert value == 2.0
        
        # 存在しないキーはデフォルト値を返す
        value = config.get("mixer.simple.nonexistent", default=100)
        assert value == 100
    finally:
        config_path.unlink()


def test_config_manager_env_var(monkeypatch):
    """環境変数の優先順位テスト"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        test_config = {
            "mixer": {
                "simple": {
                    "vocal_gain": 1.0
                }
            }
        }
        json.dump(test_config, f)
        config_path = Path(f.name)
    
    try:
        config = ConfigManager(config_path)
        
        # 環境変数を設定
        monkeypatch.setenv("VOCAL_GAIN", "5.0")
        value = config.get("mixer.simple.vocal_gain", default=0, env_var="VOCAL_GAIN")
        assert value == "5.0"  # 環境変数は文字列として返される
    finally:
        config_path.unlink()
