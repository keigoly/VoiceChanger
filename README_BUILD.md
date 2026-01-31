# EXEファイルビルドガイド

Vocal ChangeアプリケーションをEXEファイルとしてビルドする方法です。

## 前提条件

1. Python 3.8以上がインストールされていること
2. 必要な依存関係がインストールされていること
   ```bash
   pip install -r requirements.txt
   ```

## ビルド方法

### 方法1: バッチファイルを使用（推奨）

1. `build_exe.bat` をダブルクリック
2. ビルドが完了するまで待機（数分かかる場合があります）
3. `dist/VocalChange.exe` が生成されます

### 方法2: Pythonスクリプトを使用

```bash
python build_exe.py
```

### 方法3: PyInstallerを直接使用

```bash
pyinstaller vocal_change.spec
```

## ビルド設定

ビルド設定は `vocal_change.spec` ファイルで管理されています。

### 主要な設定項目

- **`console=False`**: コンソールウィンドウを非表示（GUIアプリ）
- **`onefile=True`**: 単一EXEファイルとして出力
- **`debug=False`**: デバッグモード無効（製品版）
- **`upx=True`**: UPX圧縮を使用（ファイルサイズ削減）

### カスタマイズ

#### アイコンの追加

1. `.ico` 形式のアイコンファイルを用意
2. `vocal_change.spec` の `icon=None` を `icon='path/to/icon.ico'` に変更

#### バージョン情報の変更

`version_info.txt` を編集してバージョン情報を変更できます。

## ビルド後の確認事項

1. **EXEファイルの場所**: `dist/VocalChange.exe`
2. **ファイルサイズ**: 通常50-200MB程度（依存関係により異なる）
3. **初回起動**: 初回起動時は少し時間がかかる場合があります（一時ファイルの展開）

## 配布時の注意事項

### 必要なファイル

EXEファイル単体で動作しますが、以下のファイル/フォルダが必要な場合があります：

- `config/app_settings.json` - 設定ファイル（EXEに含まれています）
- `bin/` - FFmpeg等の外部バイナリ（必要に応じて）
- `models/` - AIモデルファイル（必要に応じて）
- `RVC-beta0717/` - RVC本体（必要に応じて）

### アンチウイルスソフトの誤検知

PyInstallerで作成されたEXEファイルは、一部のアンチウイルスソフトで誤検知される場合があります。
これはPyInstallerの動作によるもので、実際にはウイルスではありません。

## トラブルシューティング

### ビルドエラー

1. **PyInstallerがインストールされていない**
   ```bash
   pip install pyinstaller
   ```

2. **モジュールが見つからない**
   - `hiddenimports` に必要なモジュールを追加

3. **データファイルが見つからない**
   - `datas` に必要なファイル/フォルダを追加

### 実行時エラー

1. **パスエラー**
   - EXE化時のパス解決が正しく行われているか確認
   - `sys.frozen` と `sys._MEIPASS` のチェックが正しく実装されているか確認

2. **モジュールインポートエラー**
   - 動的にインポートされるモジュールが `hiddenimports` に含まれているか確認

## パフォーマンス最適化

- **UPX圧縮**: ファイルサイズを削減（`upx=True`）
- **除外モジュール**: 不要なモジュールを除外してサイズ削減（`excludes`）
- **単一ファイル**: `--onefile` で単一EXEファイルに（起動は少し遅くなる）

## 参考リンク

- [PyInstaller公式ドキュメント](https://pyinstaller.org/)
- [PyInstaller specファイルリファレンス](https://pyinstaller.org/en/stable/spec-files.html)
