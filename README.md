# 🎤 Vocal Change ツールボックス

RVC（Retrieval-Based Voice Conversion）を使ったボイスチェンジプロジェクト用のツール集です。

---

## 📁 フォルダ構成

```
vocal_change/
├── README.md                    ← この文書
├── src/                         ソースコード
│   ├── tools/                   各ツールのPythonコード
│   │   ├── separator.py         音源分離
│   │   ├── vocal_cleaner.py     ハモリ除去
│   │   ├── dataset_slicer.py    データセット作成
│   │   ├── rvc_slicer.py        高品質スライサー
│   │   ├── simple_mixer.py      シンプルミックス
│   │   └── pro_mixer.py         CDクオリティミックス
│   └── gui/                     GUI関連
│       └── vocal_change_gui.py
├── scripts/                     ★ 起動用バッチファイル
│   ├── run_gui.bat              GUIを起動
│   ├── run_separator.bat        音源分離
│   ├── run_cleaner.bat          ハモリ除去
│   ├── run_slicer.bat           データセット作成
│   ├── run_mixer.bat            シンプルミックス
│   └── run_pro_mixer.bat        CDクオリティミックス
├── docs/                        ドキュメント
├── bin/                         外部バイナリ（ffmpeg等）
├── models/                      AIモデル
├── output/                      ツールの出力先
│   ├── separated/               音源分離の出力
│   ├── cleaned/                 ハモリ除去の出力
│   ├── sliced/                  スライサーの出力
│   └── mixed/                   ミキサーの出力
├── work/                        作業用フォルダ
└── RVC-beta0717/                RVC本体
```

---

## 🚀 クイックスタート

**GUIを使う場合:**
```
scripts/run_gui.bat をダブルクリック
```

**バッチファイルを使う場合:**
各 `scripts/run_*.bat` にファイルやフォルダをドラッグ＆ドロップ

---

## 🔧 ツール一覧

| ツール | スクリプト | 説明 |
|--------|-----------|------|
| **音源分離** | `run_separator.bat` | 音楽をボーカルとインストに分離 |
| **Vocal Cleaner** | `run_cleaner.bat` | ハモリ・エコーを除去 |
| **Dataset Slicer** | `run_slicer.bat` | 音声を3〜10秒に分割（RVC学習用） |
| **Simple Mixer** | `run_mixer.bat` | ボーカル＋インストの簡易ミックス |
| **Pro Mixer** | `run_pro_mixer.bat` | 3トラック合成（CDクオリティ） |

詳細は [docs/](docs/) フォルダ内のドキュメントを参照してください。

---

## 🎵 標準ワークフロー（なっちVer.制作）

```
1. [分離] run_separator.bat でボーカルとインストに分離
      ↓
2. [洗浄] run_cleaner.bat でハモリ除去
      ↓  出力: (Vocals)=ドライ, (Instrumental)=ハモリ
      ↓
3. [変換] RVC でドライボーカルをなっちの声に変換
      ↓
4. [合成] run_pro_mixer.bat で3トラックをミックス
      ↓
   ★ 完成！
```

---

## ⚙️ RVC推奨設定

| 項目 | 推奨値 | 説明 |
|------|--------|------|
| Pitch Extraction | rmvpe | ピッチ抽出アルゴリズム |
| Index Rate | 0.3〜0.4 | 検索特徴率（高すぎると震える） |
| Protect Voiceless | 0.33〜0.40 | サ行・タ行ノイズ低減 |

---

## 📂 重要なアセット

- **RVCモデル**: `RVC-beta0717/logs/natchi_v1/` 内
- **AIモデル**: `models/Kim_Vocal_2.onnx`
- **作業データ**: `work/` 内の各フォルダ
