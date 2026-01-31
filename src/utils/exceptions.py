"""
カスタム例外クラス
音声処理アプリケーション用の専用例外
"""


class VocalChangeError(Exception):
    """Vocal Changeアプリケーションの基底例外クラス"""
    pass


class AudioProcessingError(VocalChangeError):
    """音声処理エラー"""
    def __init__(self, message: str, file_path: str = None):
        super().__init__(message)
        self.file_path = file_path
        self.message = message
    
    def __str__(self):
        if self.file_path:
            return f"{self.message} (File: {self.file_path})"
        return self.message


class ModelNotFoundError(VocalChangeError):
    """モデルファイルが見つからないエラー"""
    def __init__(self, model_path: str):
        super().__init__(f"Model not found: {model_path}")
        self.model_path = model_path


class InvalidInputError(VocalChangeError):
    """無効な入力エラー"""
    def __init__(self, message: str, input_value=None):
        super().__init__(message)
        self.input_value = input_value
        self.message = message
    
    def __str__(self):
        if self.input_value:
            return f"{self.message} (Input: {self.input_value})"
        return self.message


class GPUUnavailableError(VocalChangeError):
    """GPUが利用できないエラー"""
    def __init__(self, reason: str = None):
        if reason:
            message = f"GPU unavailable: {reason}"
        else:
            message = "GPU unavailable"
        super().__init__(message)
        self.reason = reason


class FileValidationError(VocalChangeError):
    """ファイル検証エラー"""
    def __init__(self, message: str, file_path: str = None):
        super().__init__(message)
        self.file_path = file_path
        self.message = message
    
    def __str__(self):
        if self.file_path:
            return f"{self.message} (File: {self.file_path})"
        return self.message
