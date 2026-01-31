# API リファレンス

Vocal ChangeプロジェクトのAPIドキュメントです。

## モジュール一覧

### `src.utils.config_manager`

設定管理モジュール

#### `ConfigManager`

設定ファイルの読み込みと管理を行うクラス。

```python
from src.utils.config_manager import ConfigManager

config = ConfigManager()
value = config.get("mixer.simple.vocal_gain", default=0)
```

**メソッド:**

- `get(key_path: str, default: Any = None, env_var: Optional[str] = None) -> Any`
  - 設定値を取得（環境変数 > 設定ファイル > デフォルト値の順）
- `get_mixer_config(mixer_type: str = "simple") -> Dict[str, Any]`
  - ミキサー設定を取得
- `get_slicer_config() -> Dict[str, Any]`
  - スライサー設定を取得
- `get_output_dir(output_type: str) -> str`
  - 出力ディレクトリパスを取得

### `src.utils.exceptions`

カスタム例外クラス

#### 例外クラス

- `VocalChangeError`: 基底例外クラス
- `AudioProcessingError`: 音声処理エラー
- `ModelNotFoundError`: モデルファイルが見つからないエラー
- `InvalidInputError`: 無効な入力エラー
- `GPUUnavailableError`: GPUが利用できないエラー
- `FileValidationError`: ファイル検証エラー

### `src.utils.gpu_utils`

GPUユーティリティ

#### `check_gpu() -> Tuple[str, str]`

GPU(CUDA)が使用可能かチェックし、詳細情報を表示。

**戻り値:**
- `Tuple[デバイス名, GPU名]`: ("cuda" or "cpu", GPU名)

**例:**
```python
from src.utils.gpu_utils import check_gpu

device, gpu_name = check_gpu()
print(f"Using {device}: {gpu_name}")
```

#### `get_gpu_info() -> dict`

GPU情報を辞書形式で取得。

**戻り値:**
- `dict`: GPU情報辞書（available, device_count, device_name, memory_gb, cuda_version）

### `src.utils.validation`

入力検証モジュール

#### `validate_audio_file(file_path: str, check_content: bool = True) -> Tuple[bool, Optional[str]]`

音声ファイルを検証。

**パラメータ:**
- `file_path`: ファイルパス
- `check_content`: ファイル内容をチェックするか（librosaで読み込みテスト）

**戻り値:**
- `Tuple[有効かどうか, エラーメッセージ]`

**例:**
```python
from src.utils.validation import validate_audio_file

is_valid, error_msg = validate_audio_file("audio.wav")
if not is_valid:
    print(f"Error: {error_msg}")
```

#### `validate_audio_files(file_paths: List[str], check_content: bool = True) -> Tuple[List[str], List[Tuple[str, str]]]`

複数の音声ファイルを検証。

**戻り値:**
- `Tuple[有効なファイルリスト, [(ファイルパス, エラーメッセージ), ...]]`

#### `validate_folder(folder_path: str, must_contain_audio: bool = True) -> Tuple[bool, Optional[str]]`

フォルダを検証。

**パラメータ:**
- `folder_path`: フォルダパス
- `must_contain_audio`: 音声ファイルを含む必要があるか

**戻り値:**
- `Tuple[有効かどうか, エラーメッセージ]`

### `src.utils.logger`

ログ機能モジュール

#### `VocalChangeLogger`

Vocal Change用ロガークラス。

**例:**
```python
from src.utils.logger import VocalChangeLogger
from pathlib import Path

logger = VocalChangeLogger("MyApp", log_file=Path("logs/app.log"))
logger.info("Processing started")
logger.error("An error occurred")
```

**メソッド:**
- `info(message: str)`: INFOレベルのログ
- `warning(message: str)`: WARNINGレベルのログ
- `error(message: str)`: ERRORレベルのログ
- `debug(message: str)`: DEBUGレベルのログ
- `critical(message: str)`: CRITICALレベルのログ

### `src.tools.simple_mixer`

シンプルミキサー

#### `mix_audio_multi(vocal_files: List[str], inst_file: str, output_dir: Optional[str] = None) -> bool`

複数ボーカルファイルをインストにミックス。

**パラメータ:**
- `vocal_files`: ボーカルファイルのリスト
- `inst_file`: インストファイルのパス
- `output_dir`: 出力ディレクトリ（Noneの場合はボーカルファイルと同じディレクトリ）

**戻り値:**
- `bool`: 成功したかどうか

#### `mix_audio(folder_path: str) -> bool`

旧来のフォルダ指定によるミックス（後方互換）。

### `src.tools.pro_mixer`

プロミキサー

#### `pro_mix_multi(vocal_files: List[str], inst_file: str, output_dir: Optional[str] = None) -> bool`

複数ボーカルファイルをプロ品質でミックス。

**パラメータ:**
- `vocal_files`: ボーカルファイルのリスト
- `inst_file`: インストファイルのパス
- `output_dir`: 出力ディレクトリ

**戻り値:**
- `bool`: 成功したかどうか

### `src.tools.separator`

音源分離ツール

#### `process_file(input_path: str) -> bool`

音声ファイルをボーカルとインストに分離。

**パラメータ:**
- `input_path`: 入力ファイルパス

**戻り値:**
- `bool`: 成功したかどうか

### `src.tools.dataset_slicer`

データセットスライサー

#### `create_dataset(input_path: str) -> bool`

RVC学習用データセットを作成。

**パラメータ:**
- `input_path`: 入力フォルダパス

**戻り値:**
- `bool`: 成功したかどうか

## 設定ファイル

### `config/app_settings.json`

アプリケーション設定ファイル。

**主要設定:**

- `mixer`: ミキサー設定
  - `simple`: シンプルミキサー設定（vocal_gain, inst_gain）
  - `pro`: プロミキサー設定（vol_main, vol_chorus, vol_inst, do_normalize）
- `slicer`: スライサー設定（target_sr, min_sec, max_sec, silence_thresh, min_silence_len）
- `output`: 出力ディレクトリ設定
- `gpu`: GPU設定
- `audio`: 音声ファイル設定（max_file_size_mb, supported_formats）
