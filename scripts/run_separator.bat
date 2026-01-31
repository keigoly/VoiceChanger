@echo off
chcp 65001 > nul
cd /d %~dp0..

title 音源分離 (Demucs HQ)

echo.
echo ========================================================
echo  音源分離ツール (高品質モード)
echo ========================================================
echo.
echo  生成されるファイル:
echo   1. 元ファイル名_vocal_HQ.wav (歌声のみ)
echo   2. 元ファイル名_inst_HQ.wav  (伴奏のみ)
echo.

if "%~1"=="" (
    echo 音楽ファイルをこのバッチファイルにドラッグ＆ドロップしてください。
    pause
    exit /b
)

:: Pythonスクリプトを実行
python src\tools\separator.py %*

echo.
echo ========================================================
echo 処理完了！ "output\separated" フォルダを確認してください。
echo ========================================================
pause
