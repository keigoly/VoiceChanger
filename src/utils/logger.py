"""
ログ機能モジュール
ファイル出力とログレベル管理
"""
import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


class VocalChangeLogger:
    """Vocal Change用ロガー"""
    
    def __init__(self, name: str = "VocalChange", log_file: Optional[Path] = None, level: int = logging.INFO):
        """
        初期化
        
        Args:
            name: ロガー名
            log_file: ログファイルのパス（Noneの場合はファイル出力なし）
            level: ログレベル
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # 既存のハンドラーをクリア
        self.logger.handlers.clear()
        
        # フォーマッター
        formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # コンソールハンドラー
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # ファイルハンドラー（指定された場合）
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def info(self, message: str):
        """INFOレベルのログ"""
        self.logger.info(message)
    
    def warning(self, message: str):
        """WARNINGレベルのログ"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """ERRORレベルのログ"""
        self.logger.error(message)
    
    def debug(self, message: str):
        """DEBUGレベルのログ"""
        self.logger.debug(message)
    
    def critical(self, message: str):
        """CRITICALレベルのログ"""
        self.logger.critical(message)


def get_logger(name: str = "VocalChange", log_dir: Optional[Path] = None) -> VocalChangeLogger:
    """
    ロガーを取得
    
    Args:
        name: ロガー名
        log_dir: ログディレクトリ（Noneの場合はファイル出力なし）
    
    Returns:
        VocalChangeLoggerインスタンス
    """
    log_file = None
    if log_dir:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_dir / f"vocal_change_{timestamp}.log"
    
    return VocalChangeLogger(name, log_file)
