@echo off
chcp 65001 > nul
cd /d %~dp0..

title Simple Mixer

echo.
echo ========================================================
echo  Simple Mixer (2-Track Mix)
echo ========================================================
echo.

if "%~1"=="" (
    echo フォルダをこのバッチファイルにドラッグ＆ドロップしてください。
    echo.
    echo フォルダ内に以下のファイルを配置してください:
    echo   - ボーカル（ファイル名に vocal/natchi/voice を含む）
    echo   - インスト（ファイル名に inst を含む）
    pause
    exit /b
)

python src\tools\simple_mixer.py "%~1"

echo.
echo ========================================================
echo 処理完了！
echo ========================================================
pause
