"""
パス解決ユーティリティ
EXE化時と通常実行時のパス解決を統一
"""
import sys
from pathlib import Path


def get_project_dir() -> Path:
    """
    プロジェクトルートディレクトリを取得
    
    Returns:
        プロジェクトルートのPathオブジェクト
    """
    if getattr(sys, 'frozen', False):
        # EXEファイルとして実行されている場合
        return Path(sys.executable).parent
    else:
        # 通常のPythonスクリプトとして実行されている場合
        # このファイルからプロジェクトルートを計算
        return Path(__file__).parent.parent.parent


def get_data_dir() -> Path:
    """
    データファイルディレクトリを取得（EXE化時は一時展開ディレクトリ）
    
    Returns:
        データファイルディレクトリのPathオブジェクト
    """
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # EXE化時：一時展開ディレクトリ
        return Path(sys._MEIPASS)
    else:
        # 通常実行時：プロジェクトルート
        return get_project_dir()


def get_tools_dir() -> Path:
    """
    ツールディレクトリを取得
    
    Returns:
        ツールディレクトリのPathオブジェクト
    """
    return get_data_dir() / "src" / "tools"


def get_config_dir() -> Path:
    """
    設定ディレクトリを取得
    
    Returns:
        設定ディレクトリのPathオブジェクト
    """
    return get_data_dir() / "config"


def get_output_dir() -> Path:
    """
    出力ディレクトリを取得（プロジェクトルート基準）
    
    Returns:
        出力ディレクトリのPathオブジェクト
    """
    return get_project_dir() / "output"


def get_rvc_dir() -> Path:
    """
    RVC-beta0717ディレクトリを取得（プロジェクトルート基準）
    
    Returns:
        RVCディレクトリのPathオブジェクト
    """
    return get_project_dir() / "RVC-beta0717"
