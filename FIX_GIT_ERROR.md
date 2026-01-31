# Gitエラーの原因と解決方法

## エラーの原因

画像で確認されたエラー：
```
error: could not lock config file G:/vocal_change/.git/config: File exists
fatal: could not set 'core.repositoryformatversion' to '0'
fatal: not a git repository (or any of the parent directories): .git
```

### 原因の詳細

1. **`.git/config.lock`ファイルが残っている**
   - Gitが設定ファイルを書き込む際に作成するロックファイル
   - 何らかの理由で削除されずに残っている
   - このファイルが存在すると、Gitが設定ファイルにアクセスできない

2. **`.git/config`ファイルが存在しない**
   - 不完全な`.git`フォルダの状態
   - Gitリポジトリとして機能しない

3. **他のプロセスが`.git`フォルダを使用している可能性**
   - VS Code（現在開いている可能性が高い）
   - GitHub Desktop
   - その他のGitクライアント

## 解決方法

### 方法1: VS Codeを閉じてから実行（推奨）

1. **VS Codeを完全に閉じる**
   - すべてのVS Codeウィンドウを閉じる
   - タスクマネージャーで`Code.exe`プロセスが残っていないか確認

2. **PowerShellを管理者権限で開く**
   - Windowsキー + X → 「Windows PowerShell (管理者)」を選択

3. **以下のコマンドを実行**
   ```powershell
   cd g:\vocal_change
   
   # .gitフォルダを強制削除
   Remove-Item -Path .git -Recurse -Force
   
   # Gitリポジトリを初期化
   git init
   git add .
   git commit -m "Initial commit: Vocal Change tool with EXE support"
   git branch -M main
   git remote add origin https://github.com/keigoly/VoiceChanger.git
   git push -u origin main
   ```

### 方法2: エクスプローラーで手動削除

1. **VS Codeを閉じる**

2. **エクスプローラーで`.git`フォルダを開く**
   - `g:\vocal_change\.git`に移動

3. **フォルダ内のファイルを削除**
   - `config.lock`ファイルを削除
   - その他のファイルも削除を試みる

4. **`.git`フォルダ自体を削除**
   - 削除できない場合は、管理者権限で実行

5. **PowerShellでGit操作を実行**
   ```powershell
   cd g:\vocal_change
   git init
   git add .
   git commit -m "Initial commit: Vocal Change tool with EXE support"
   git branch -M main
   git remote add origin https://github.com/keigoly/VoiceChanger.git
   git push -u origin main
   ```

### 方法3: 新しいディレクトリでGitリポジトリを作成

1. **新しいディレクトリを作成**
   ```powershell
   mkdir g:\vocal_change_clean
   ```

2. **ファイルをコピー（.gitフォルダを除く）**
   ```powershell
   cd g:\vocal_change
   Get-ChildItem -Exclude .git | Copy-Item -Destination g:\vocal_change_clean -Recurse -Force
   ```

3. **新しいディレクトリでGit操作**
   ```powershell
   cd g:\vocal_change_clean
   git init
   git add .
   git commit -m "Initial commit: Vocal Change tool with EXE support"
   git branch -M main
   git remote add origin https://github.com/keigoly/VoiceChanger.git
   git push -u origin main
   ```

### 方法4: GitHub Desktopを使用（最も簡単）

1. **GitHub Desktopを開く**

2. **File > Add Local Repository**
   - `g:\vocal_change`を選択
   - エラーが出る場合は、`.git`フォルダを削除してから再試行

3. **Repository > Publish repository**
   - リポジトリ名: `VoiceChanger`
   - プライベート設定を選択
   - Publish repositoryをクリック

## トラブルシューティング

### エラー: "Permission denied"
→ 管理者権限でPowerShellを実行してください。

### エラー: "ファイルが使用中です"
→ VS Codeや他のGitクライアントを完全に閉じてください。

### エラー: "remote origin already exists"
→ 以下のコマンドでリモートを削除してから再追加：
```powershell
git remote remove origin
git remote add origin https://github.com/keigoly/VoiceChanger.git
```
