"""
設定管理モジュール
設定ファイルの読み込みと環境変数の優先順位処理
"""
import os
import json
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigManager:
    """設定管理クラス"""
    
    def __init__(self, config_file: Optional[Path] = None):
        """
        初期化
        
        Args:
            config_file: 設定ファイルのパス（Noneの場合はデフォルトパスを使用）
        """
        if config_file is None:
            # EXE化時のパス解決（PyInstaller対応）
            import sys
            # #region agent log
            try:
                LOG_PATH_UTILS = Path(__file__).parent.parent.parent / ".cursor" / "debug.log"
                import json as _json
                log_entry = {
                    "sessionId": "debug-session",
                    "runId": "run1",
                    "hypothesisId": "D",
                    "location": "config_manager.py:25",
                    "message": "ConfigManager path resolution",
                    "data": {
                        "frozen": getattr(sys, 'frozen', False),
                        "has_MEIPASS": hasattr(sys, '_MEIPASS'),
                        "_MEIPASS": str(Path(sys._MEIPASS)) if hasattr(sys, '_MEIPASS') else None,
                        "executable": str(sys.executable) if hasattr(sys, 'executable') else None
                    },
                    "timestamp": int(__import__("time").time() * 1000)
                }
                with open(LOG_PATH_UTILS, "a", encoding="utf-8") as f:
                    f.write(_json.dumps(log_entry, ensure_ascii=False) + "\n")
            except: pass
            # #endregion
            
            if getattr(sys, 'frozen', False):
                # EXEファイルとして実行されている場合
                if hasattr(sys, '_MEIPASS'):
                    # 一時展開ディレクトリ
                    base_dir = Path(sys._MEIPASS)
                else:
                    base_dir = Path(sys.executable).parent
                config_file = base_dir / "config" / "app_settings.json"
                # #region agent log
                try:
                    log_entry = {
                        "sessionId": "debug-session",
                        "runId": "run1",
                        "hypothesisId": "D",
                        "location": "config_manager.py:42",
                        "message": "EXE mode config path",
                        "data": {"config_file": str(config_file), "exists": config_file.exists()},
                        "timestamp": int(__import__("time").time() * 1000)
                    }
                    with open(LOG_PATH_UTILS, "a", encoding="utf-8") as f:
                        f.write(_json.dumps(log_entry, ensure_ascii=False) + "\n")
                except: pass
                # #endregion
            else:
                # 通常のPythonスクリプトとして実行されている場合
                script_dir = Path(__file__).parent.parent.parent
                config_file = script_dir / "config" / "app_settings.json"
                # #region agent log
                try:
                    log_entry = {
                        "sessionId": "debug-session",
                        "runId": "run1",
                        "hypothesisId": "D",
                        "location": "config_manager.py:52",
                        "message": "Normal mode config path",
                        "data": {"config_file": str(config_file), "exists": config_file.exists()},
                        "timestamp": int(__import__("time").time() * 1000)
                    }
                    with open(LOG_PATH_UTILS, "a", encoding="utf-8") as f:
                        f.write(_json.dumps(log_entry, ensure_ascii=False) + "\n")
                except: pass
                # #endregion
        
        self.config_file = config_file
        self._config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self) -> None:
        """
        設定ファイルを読み込む
        
        Raises:
            FileNotFoundError: 設定ファイルが見つからない場合（警告のみ、エラーにはしない）
            json.JSONDecodeError: JSONの解析に失敗した場合（警告のみ）
        """
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
            except Exception as e:
                print(f"[WARN] Failed to load config: {e}")
                self._config = {}
        else:
            print(f"[WARN] Config file not found: {self.config_file}")
            self._config = {}
    
    def get(self, key_path: str, default: Any = None, env_var: Optional[str] = None) -> Any:
        """
        設定値を取得（環境変数 > 設定ファイル > デフォルト値の順）
        
        Args:
            key_path: 設定キーのパス（例: "mixer.simple.vocal_gain"）
            default: デフォルト値
            env_var: 環境変数名（指定された場合、環境変数を優先）
        
        Returns:
            設定値
        """
        # 環境変数をチェック
        if env_var:
            env_value = os.environ.get(env_var)
            if env_value is not None:
                # 環境変数の値を適切な型に変換
                try:
                    # JSON形式の可能性を考慮
                    return json.loads(env_value)
                except (json.JSONDecodeError, ValueError):
                    # 文字列として扱う
                    return env_value
        
        # 設定ファイルから取得
        keys = key_path.split('.')
        value = self._config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value if value is not None else default
    
    def get_mixer_config(self, mixer_type: str = "simple") -> Dict[str, Any]:
        """
        ミキサー設定を取得
        
        Args:
            mixer_type: "simple" または "pro"
        
        Returns:
            ミキサー設定辞書。設定ファイルに存在しない場合は空の辞書を返す
        
        Example:
            >>> config = ConfigManager()
            >>> mixer_config = config.get_mixer_config("simple")
            >>> vocal_gain = mixer_config.get("vocal_gain", 0)
        """
        return self.get(f"mixer.{mixer_type}", {})
    
    def get_slicer_config(self) -> Dict[str, Any]:
        """
        スライサー設定を取得
        
        Returns:
            スライサー設定辞書
        """
        return self.get("slicer", {})
    
    def get_dataset_slicer_config(self) -> Dict[str, Any]:
        """
        データセットスライサー設定を取得
        
        Returns:
            データセットスライサー設定辞書
        """
        return self.get("dataset_slicer", {})
    
    def get_output_dir(self, output_type: str) -> str:
        """
        出力ディレクトリパスを取得
        
        Args:
            output_type: "separated", "cleaned", "sliced", "converted", "mixed"
        
        Returns:
            出力ディレクトリパス
        """
        return self.get(f"output.{output_type}", f"output/{output_type}")
    
    def get_gpu_config(self) -> Dict[str, Any]:
        """
        GPU設定を取得
        
        Returns:
            GPU設定辞書
        """
        return self.get("gpu", {})
    
    def get_audio_config(self) -> Dict[str, Any]:
        """
        音声ファイル設定を取得
        
        Returns:
            音声ファイル設定辞書
        """
        return self.get("audio", {})


# グローバル設定マネージャーインスタンス
_config_manager: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """
    グローバル設定マネージャーを取得
    
    Returns:
        ConfigManagerインスタンス
    """
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager
