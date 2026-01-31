"""
GPUユーティリティ
GPU/CUDAのチェックと情報取得
"""
from typing import Tuple, Optional
from .exceptions import GPUUnavailableError


def check_gpu() -> Tuple[str, str]:
    """
    GPU(CUDA)が使用可能かチェックし、詳細情報を表示
    
    Returns:
        Tuple[デバイス名, GPU名]: ("cuda" or "cpu", GPU名)
    
    Raises:
        GPUUnavailableError: GPUが必要だが利用できない場合
    """
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        
        if cuda_available:
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            return "cuda", gpu_name
        else:
            return "cpu", "CPU"
    except ImportError:
        return "cpu", "CPU"
    except Exception as e:
        raise GPUUnavailableError(f"Error checking GPU: {e}")


def get_gpu_info() -> dict:
    """
    GPU情報を辞書形式で取得
    
    Returns:
        GPU情報辞書
    """
    try:
        import torch
        info = {
            "available": torch.cuda.is_available(),
            "device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
        }
        
        if info["available"]:
            info["device_name"] = torch.cuda.get_device_name(0)
            props = torch.cuda.get_device_properties(0)
            info["memory_gb"] = props.total_memory / (1024**3)
            info["cuda_version"] = torch.version.cuda
        else:
            info["device_name"] = "CPU"
            info["memory_gb"] = 0
            info["cuda_version"] = None
        
        return info
    except ImportError:
        return {
            "available": False,
            "device_count": 0,
            "device_name": "CPU",
            "memory_gb": 0,
            "cuda_version": None
        }
