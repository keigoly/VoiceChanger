"""
例外クラスのテスト
"""
import pytest
from src.utils.exceptions import (
    VocalChangeError,
    AudioProcessingError,
    ModelNotFoundError,
    InvalidInputError,
    GPUUnavailableError,
    FileValidationError
)


def test_audio_processing_error():
    """AudioProcessingErrorのテスト"""
    error = AudioProcessingError("Test error", "test.wav")
    assert str(error) == "Test error (File: test.wav)")
    assert error.file_path == "test.wav"
    assert error.message == "Test error"


def test_model_not_found_error():
    """ModelNotFoundErrorのテスト"""
    error = ModelNotFoundError("/path/to/model.pth")
    assert "model.pth" in str(error)
    assert error.model_path == "/path/to/model.pth"


def test_invalid_input_error():
    """InvalidInputErrorのテスト"""
    error = InvalidInputError("Invalid input", input_value="bad_value")
    assert "Invalid input" in str(error)
    assert "bad_value" in str(error)
    assert error.input_value == "bad_value"


def test_gpu_unavailable_error():
    """GPUUnavailableErrorのテスト"""
    error = GPUUnavailableError("CUDA not installed")
    assert "GPU unavailable" in str(error)
    assert error.reason == "CUDA not installed"


def test_file_validation_error():
    """FileValidationErrorのテスト"""
    error = FileValidationError("File is corrupted", "test.wav")
    assert "File is corrupted" in str(error)
    assert "test.wav" in str(error)
    assert error.file_path == "test.wav"


def test_exception_inheritance():
    """例外の継承関係のテスト"""
    assert issubclass(AudioProcessingError, VocalChangeError)
    assert issubclass(ModelNotFoundError, VocalChangeError)
    assert issubclass(InvalidInputError, VocalChangeError)
    assert issubclass(GPUUnavailableError, VocalChangeError)
    assert issubclass(FileValidationError, VocalChangeError)
