@echo off
chcp 65001 > nul
cd /d %~dp0..

title Pro Mixer (CD Quality)

echo.
echo ========================================================
echo  Pro Mixer (CD Quality 3-Track Mix)
echo ========================================================
echo.

if "%~1"=="" (
    echo フォルダをこのバッチファイルにドラッグ＆ドロップしてください。
    echo.
    echo フォルダ内に以下のファイルを配置してください:
    echo   - RVC変換後ボーカル（ファイル名に natchi/main/change を含む）
    echo   - ハモリ成分（ファイル名に (Instrumental) を含む）
    echo   - 伴奏（ファイル名に inst_hq/instrumental_hq を含む）
    pause
    exit /b
)

python src\tools\pro_mixer.py "%~1"

echo.
echo ========================================================
echo 処理完了！ CDクオリティのミックスが完成しました。
echo ========================================================
pause
