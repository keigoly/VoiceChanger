@echo off
chcp 65001 > nul
cd /d %~dp0..

title Dataset Slicer

:: 何もドロップされなかった場合のチェック
if "%~1"=="" (
    echo フォルダをこのバッチファイルにドラッグ＆ドロップしてください。
    pause
    exit /b
)

:: Pythonスクリプトを実行（ドロップされたパスを引数として渡す）
python src\tools\dataset_slicer.py "%~1"

echo.
echo 処理が完了しました。
echo "output\sliced" フォルダを確認してください。
pause > nul
