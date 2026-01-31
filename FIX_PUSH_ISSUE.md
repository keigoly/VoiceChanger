# GitHubプッシュ問題の解決手順

## 問題の原因

1. **HTTP 408タイムアウト**: 1.50 GiBのデータ送信でタイムアウト
2. **`.git/config.lock`ロック**: 設定ファイルがロックされている
3. **プロキシ設定**: 127.0.0.1:9への接続エラー

## 解決手順（管理者権限のPowerShellで実行）

```powershell
cd g:\vocal_change

# 1. ロックファイルを削除
Remove-Item .git\config.lock -Force -ErrorAction SilentlyContinue
Remove-Item .git\index.lock -Force -ErrorAction SilentlyContinue

# 2. プロキシ環境変数をクリア
$env:HTTP_PROXY = $null
$env:HTTPS_PROXY = $null
$env:http_proxy = $null
$env:https_proxy = $null

# 3. GitのHTTP設定をローカルに追加（タイムアウト対策）
git config --local http.postBuffer 524288000
git config --local http.lowSpeedLimit 0
git config --local http.lowSpeedTime 999999

# 4. プロキシ設定を無効化
git config --local --unset http.proxy
git config --local --unset https.proxy

# 5. リモート接続をテスト
git ls-remote origin

# 6. プッシュを実行
git push -u origin main
```

## 代替方法: 小さなコミットに分割

もし上記の方法でもタイムアウトする場合：

```powershell
cd g:\vocal_change

# 現在のコミットを確認
git log --oneline

# 履歴をリセット（ローカルのみ）
git reset --soft HEAD~2

# 小さなコミットに分割
git add .gitignore
git commit -m "Update .gitignore to exclude large files"

git add src/
git commit -m "Add source code"

git add config/
git commit -m "Add configuration files"

# 各コミットを個別にプッシュ
git push -u origin main
```

## 最終手段: 新しいリポジトリで開始

```powershell
# 1. 新しいブランチを作成
git checkout -b main-clean

# 2. 大きなファイルを除外した状態でコミット
git add .
git commit -m "Initial commit without large files"

# 3. 新しいブランチをプッシュ
git push -u origin main-clean

# 4. GitHubでmain-cleanをmainに設定
```
