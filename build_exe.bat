@echo off
chcp 65001 > nul
cd /d %~dp0

title Vocal Change EXE Builder

echo.
echo ========================================
echo   Vocal Change EXE ビルドスクリプト
echo ========================================
echo.

REM PyInstallerのインストール確認
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo [INFO] PyInstaller をインストールしています...
    pip install pyinstaller
    if errorlevel 1 (
        echo [ERROR] PyInstaller のインストールに失敗しました
        pause
        exit /b 1
    )
)

echo.
echo [INFO] EXEファイルをビルドしています...
echo       この処理には数分かかる場合があります
echo.

python build_exe.py

if errorlevel 1 (
    echo.
    echo [ERROR] ビルドに失敗しました
    pause
    exit /b 1
)

echo.
echo ========================================
echo  ビルド完了！
echo ========================================
echo.
echo EXEファイルの場所: dist\VocalChange.exe
echo.
echo 注意: 初回起動時は少し時間がかかる場合があります
echo.

pause
