"""
GPUユーティリティのテスト
"""
import pytest
from src.utils.gpu_utils import check_gpu, get_gpu_info


def test_check_gpu():
    """GPUチェックのテスト（エラーにならないことを確認）"""
    device, gpu_name = check_gpu()
    assert device in ["cuda", "cpu"]
    assert isinstance(gpu_name, str)
    assert len(gpu_name) > 0


def test_get_gpu_info():
    """GPU情報取得のテスト"""
    info = get_gpu_info()
    assert isinstance(info, dict)
    assert "available" in info
    assert "device_count" in info
    assert "device_name" in info
    assert isinstance(info["available"], bool)
    assert isinstance(info["device_count"], int)
    assert isinstance(info["device_name"], str)
