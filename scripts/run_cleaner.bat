@echo off
:: 文字コードをUTF-8に設定
chcp 65001 > nul
:: Pythonの出力もUTF-8に強制する
set PYTHONIOENCODING=utf-8

cd /d %~dp0..
title Vocal Cleaner (ハモリ・エコー除去)

echo.
echo ========================================================
echo  ハモリ・エコー除去処理を開始します
echo ========================================================
echo.

:: ドロップ確認
if "%~1"=="" (
    echo [!] ファイルがドロップされていません。
    echo.
    echo 処理したい音声ファイルを、このアイコンに
    echo ドラッグ＆ドロップしてください。
    echo.
    pause
    exit /b
)

:: FFmpegのパスを追加
set PATH=%~dp0..\bin;%PATH%

:: Pythonスクリプト実行
echo 読み込み中... (GPUエラーが出ても自動でCPU処理に切り替わります)
echo --------------------------------------------------------
python src\tools\vocal_cleaner.py "%~1"
echo --------------------------------------------------------

echo.
echo 処理が終了しました。
echo フォルダの中に「cleaned_output」ができているか確認してください。
echo.
pause
