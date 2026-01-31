@echo off
chcp 65001 > nul
cd /d %~dp0..

title Vocal Change GUI

echo.
echo ========================================
echo   Vocal Change GUI を起動しています...
echo ========================================
echo.

python src\gui\vocal_change_gui.py

if errorlevel 1 (
    echo.
    echo [エラー] GUIの起動に失敗しました。
    echo.
    echo 以下を確認してください:
    echo   1. Python がインストールされているか
    echo   2. pip install customtkinter tkinterdnd2 を実行したか
    echo.
    pause
)
