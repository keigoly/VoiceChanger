@echo off
chcp 65001 > nul
echo ========================================
echo GitHubへのプッシュスクリプト
echo ========================================
echo.

cd /d "%~dp0"

echo [1/6] .gitフォルダのロックファイルを削除中...
if exist .git\config.lock (
    del /f /q .git\config.lock 2>nul
    echo   ロックファイルを削除しました
) else (
    echo   ロックファイルは存在しません
)

echo.
echo [2/6] Gitリポジトリを初期化中...
if not exist .git (
    git init
    if errorlevel 1 (
        echo   エラー: Gitリポジトリの初期化に失敗しました
        pause
        exit /b 1
    )
    echo   Gitリポジトリを初期化しました
) else (
    echo   .gitフォルダが既に存在します
)

echo.
echo [3/6] ファイルをステージング中...
git add .
if errorlevel 1 (
    echo   エラー: ファイルのステージングに失敗しました
    pause
    exit /b 1
)
echo   ファイルをステージングしました

echo.
echo [4/6] コミット中...
git commit -m "Initial commit: Vocal Change tool with EXE support"
if errorlevel 1 (
    echo   警告: コミットに失敗しました（既にコミット済みの可能性があります）
)

echo.
echo [5/6] ブランチをmainに設定中...
git branch -M main
if errorlevel 1 (
    echo   警告: ブランチの設定に失敗しました
)

echo.
echo [6/6] リモートリポジトリを追加中...
git remote remove origin 2>nul
git remote add origin https://github.com/keigoly/VoiceChanger.git
if errorlevel 1 (
    echo   エラー: リモートリポジトリの追加に失敗しました
    pause
    exit /b 1
)
echo   リモートリポジトリを追加しました

echo.
echo [7/7] GitHubにプッシュ中...
echo   認証情報の入力が必要な場合があります
git push -u origin main
if errorlevel 1 (
    echo.
    echo   エラー: プッシュに失敗しました
    echo   以下の可能性があります:
    echo   - GitHubの認証情報が正しくない
    echo   - リポジトリがまだ作成されていない
    echo   - ネットワーク接続の問題
    echo.
    echo   手動で以下のコマンドを実行してください:
    echo   git push -u origin main
    pause
    exit /b 1
)

echo.
echo ========================================
echo プッシュが完了しました！
echo ========================================
echo.
pause
