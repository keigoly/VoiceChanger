"""
パフォーマンスユーティリティ
メモリ管理とパフォーマンス最適化
"""
import gc
import sys
from typing import Optional, Callable, Any


def cleanup_memory():
    """メモリをクリーンアップ"""
    gc.collect()


def estimate_processing_time(file_size_mb: float, processing_rate_mb_per_sec: float = 10.0) -> float:
    """
    処理時間を見積もる
    
    Args:
        file_size_mb: ファイルサイズ（MB）
        processing_rate_mb_per_sec: 処理速度（MB/秒、デフォルト10MB/秒）
    
    Returns:
        見積もり時間（秒）
    """
    return file_size_mb / processing_rate_mb_per_sec


def format_time(seconds: float) -> str:
    """
    時間をフォーマット
    
    Args:
        seconds: 秒数
    
    Returns:
        フォーマットされた時間文字列（例: "1分23秒"）
    """
    if seconds < 60:
        return f"{int(seconds)}秒"
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    if minutes < 60:
        return f"{minutes}分{secs}秒"
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    return f"{hours}時間{mins}分"


def memory_usage_mb() -> float:
    """
    現在のメモリ使用量を取得（MB）
    
    Returns:
        メモリ使用量（MB）
    """
    try:
        import psutil
        process = psutil.Process()
        return process.memory_info().rss / (1024 * 1024)
    except ImportError:
        # psutilがインストールされていない場合
        return 0.0


def with_memory_cleanup(func: Callable) -> Callable:
    """
    メモリクリーンアップ付きデコレータ
    
    Args:
        func: デコレートする関数
    
    Returns:
        デコレートされた関数
    """
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            cleanup_memory()
    return wrapper
