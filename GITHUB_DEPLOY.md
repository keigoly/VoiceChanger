# GitHubへのデプロイ手順

## 問題
`.git`フォルダがロックされているため、自動でのGit操作ができません。

## 解決方法

### 方法1: 手動で.gitフォルダを削除してから実行

1. **すべてのGit関連プロセスを終了**
   - GitHub Desktop、SourceTreeなどのGitクライアントを閉じる
   - VS Code、PyCharmなどのIDEを閉じる
   - エクスプローラーで`.git`フォルダを開いていないことを確認

2. **.gitフォルダを削除**
   - エクスプローラーで`g:\vocal_change\.git`フォルダを開く
   - フォルダ内のすべてのファイルを削除（削除できない場合は管理者権限で実行）
   - `.git`フォルダ自体を削除

3. **PowerShellまたはコマンドプロンプトで実行**
   ```powershell
   cd g:\vocal_change
   git init
   git add .
   git commit -m "Initial commit: Vocal Change tool with EXE support"
   git branch -M main
   git remote add origin https://github.com/keigoly/VoiceChanger.git
   git push -u origin main
   ```

### 方法2: 新しいディレクトリでGitリポジトリを作成

1. **新しいディレクトリを作成**
   ```powershell
   mkdir g:\vocal_change_clean
   cd g:\vocal_change_clean
   ```

2. **ファイルをコピー**
   ```powershell
   xcopy /E /I /H /Y g:\vocal_change\* g:\vocal_change_clean\
   ```

3. **Git操作を実行**
   ```powershell
   cd g:\vocal_change_clean
   git init
   git add .
   git commit -m "Initial commit: Vocal Change tool with EXE support"
   git branch -M main
   git remote add origin https://github.com/keigoly/VoiceChanger.git
   git push -u origin main
   ```

### 方法3: GitHub Desktopを使用

1. GitHub Desktopを開く
2. File > Add Local Repository
3. `g:\vocal_change`を選択
4. Repository > Publish repository
5. リポジトリ名: `VoiceChanger`
6. プライベート設定を選択
7. Publish repositoryをクリック

## 認証について

初回プッシュ時は、GitHubの認証情報の入力が必要です：
- **ユーザー名**: GitHubのユーザー名
- **パスワード**: GitHubのパーソナルアクセストークン（PAT）
  - パスワードではなく、PATを使用してください
  - PATの作成方法: GitHub > Settings > Developer settings > Personal access tokens > Tokens (classic)

## トラブルシューティング

### エラー: "fatal: not a git repository"
→ `.git`フォルダが存在しないか、不完全です。`git init`を実行してください。

### エラー: "Permission denied"
→ 管理者権限でPowerShellまたはコマンドプロンプトを実行してください。

### エラー: "remote origin already exists"
→ 以下のコマンドでリモートを削除してから再追加：
```powershell
git remote remove origin
git remote add origin https://github.com/keigoly/VoiceChanger.git
```

### エラー: "failed to push some refs"
→ リモートリポジトリが既に存在する場合：
```powershell
git push -u origin main --force
```
※注意: `--force`は既存の履歴を上書きします。
