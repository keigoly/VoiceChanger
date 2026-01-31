"""
Vocal Change GUI - ワークフローベースUI v2.3
ステップバイステップで音声処理を行う
RVC用高品質データスライサー機能搭載
"""
import os
import sys
import subprocess
import threading
import queue
import json
from pathlib import Path

# #region agent log
# EXE化時のログパス解決
if getattr(sys, 'frozen', False):
    if hasattr(sys, '_MEIPASS'):
        LOG_BASE = Path(sys.executable).parent
    else:
        LOG_BASE = Path(sys.executable).parent
else:
    LOG_BASE = Path(__file__).parent.parent.parent

LOG_PATH = LOG_BASE / ".cursor" / "debug.log"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

def _debug_log(location, message, data=None, hypothesis_id=None):
    try:
        import json as _json
        import time as _time
        log_entry = {
            "sessionId": "debug-session",
            "runId": "run1",
            "hypothesisId": hypothesis_id or "A",
            "location": location,
            "message": message,
            "data": data or {},
            "timestamp": int(_time.time() * 1000)
        }
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(_json.dumps(log_entry, ensure_ascii=False) + "\n")
    except Exception as e:
        # ログ書き込み失敗時もエラーをファイルに出力
        try:
            error_log = LOG_BASE / "vocal_change_error.log"
            with open(error_log, "a", encoding="utf-8") as f:
                f.write(f"[{_time.time()}] Debug log write failed: {e}\n")
        except: pass
# #endregion

# #region agent log
_debug_log("vocal_change_gui.py:17", "Entry: Importing modules", {"sys_frozen": getattr(sys, 'frozen', False), "_MEIPASS": hasattr(sys, '_MEIPASS')}, "A")
# #endregion

try:
    import customtkinter as ctk
    # #region agent log
    _debug_log("vocal_change_gui.py:21", "customtkinter imported successfully", {}, "B")
    # #endregion
except Exception as e:
    # #region agent log
    _debug_log("vocal_change_gui.py:24", "customtkinter import failed", {"error": str(e)}, "B")
    # #endregion
    raise

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    # #region agent log
    _debug_log("vocal_change_gui.py:28", "tkinterdnd2 imported successfully", {}, "B")
    # #endregion
except Exception as e:
    # #region agent log
    _debug_log("vocal_change_gui.py:31", "tkinterdnd2 import failed", {"error": str(e)}, "B")
    # #endregion
    raise

# バリデーション機能をインポート
# #region agent log
_debug_log("vocal_change_gui.py:35", "Before path setup", {"__file__": str(__file__), "parent": str(Path(__file__).parent.parent)}, "A")
# #endregion

sys.path.insert(0, str(Path(__file__).parent.parent))
# #region agent log
_debug_log("vocal_change_gui.py:38", "After sys.path.insert", {"sys_path": sys.path[:3]}, "A")
# #endregion

try:
    from utils.validation import validate_audio_file, validate_folder, validate_audio_files
    from utils.exceptions import FileValidationError, InvalidInputError
    # tool_runnerもインポート（EXE化時用）
    try:
        from tool_runner import run_tool_direct, run_tool_subprocess
    except ImportError:
        # tool_runnerが見つからない場合（通常は発生しない）
        pass
    # #region agent log
    _debug_log("vocal_change_gui.py:42", "utils modules imported successfully", {}, "B")
    # #endregion
except Exception as e:
    # #region agent log
    _debug_log("vocal_change_gui.py:45", "utils modules import failed", {"error": str(e), "traceback": __import__("traceback").format_exc()}, "B")
    # #endregion
    raise

# ===== 設定 =====
APP_NAME = "Vocal Change"
WINDOW_SIZE = "1100x700"

# #region agent log
_debug_log("vocal_change_gui.py:50", "Before path resolution", {"sys_frozen": getattr(sys, 'frozen', False), "has_MEIPASS": hasattr(sys, '_MEIPASS')}, "A")
# #endregion

# EXE化時のパス解決（PyInstaller対応）
if getattr(sys, 'frozen', False):
    # EXEファイルとして実行されている場合
    BASE_DIR = Path(sys.executable).parent
    # #region agent log
    _debug_log("vocal_change_gui.py:56", "EXE mode: BASE_DIR set", {"BASE_DIR": str(BASE_DIR), "executable": str(sys.executable)}, "A")
    # #endregion
    # PyInstallerの一時ディレクトリから実際のディレクトリを取得
    if hasattr(sys, '_MEIPASS'):
        # 一時展開ディレクトリ（データファイルはここに展開される）
        TEMP_DIR = Path(sys._MEIPASS)
        # データファイルは一時ディレクトリから読み込む
        DATA_DIR = TEMP_DIR
        # 実行ファイルのディレクトリをプロジェクトルートとして使用（出力先など）
        PROJECT_DIR = BASE_DIR
        # #region agent log
        _debug_log("vocal_change_gui.py:63", "EXE mode: _MEIPASS found", {"TEMP_DIR": str(TEMP_DIR), "DATA_DIR": str(DATA_DIR), "PROJECT_DIR": str(PROJECT_DIR)}, "A")
        # #endregion
    else:
        PROJECT_DIR = BASE_DIR
        TEMP_DIR = BASE_DIR
        DATA_DIR = BASE_DIR
        # #region agent log
        _debug_log("vocal_change_gui.py:68", "EXE mode: no _MEIPASS", {"PROJECT_DIR": str(PROJECT_DIR)}, "A")
        # #endregion
else:
    # 通常のPythonスクリプトとして実行されている場合
    SCRIPT_DIR = Path(__file__).parent
    PROJECT_DIR = SCRIPT_DIR.parent.parent  # vocal_change フォルダ
    TEMP_DIR = PROJECT_DIR
    DATA_DIR = PROJECT_DIR
    # #region agent log
    _debug_log("vocal_change_gui.py:75", "Normal mode: path resolution", {"SCRIPT_DIR": str(SCRIPT_DIR), "PROJECT_DIR": str(PROJECT_DIR)}, "A")
    # #endregion

# データファイルはDATA_DIRから、出力はPROJECT_DIRに
TOOLS_DIR = DATA_DIR / "src" / "tools"
OUTPUT_DIR = PROJECT_DIR / "output"
CONFIG_FILE = DATA_DIR / "config" / "window_settings.json"  # ウィンドウ設定保存先（読み込み）
CONFIG_SAVE_FILE = PROJECT_DIR / "config" / "window_settings.json"  # ウィンドウ設定保存先（書き込み）
FONT_FAMILY = "けいふぉんと"

# #region agent log
_debug_log("vocal_change_gui.py:82", "Path resolution complete", {
    "PROJECT_DIR": str(PROJECT_DIR),
    "DATA_DIR": str(DATA_DIR),
    "TOOLS_DIR": str(TOOLS_DIR),
    "OUTPUT_DIR": str(OUTPUT_DIR),
    "CONFIG_FILE": str(CONFIG_FILE),
    "TOOLS_DIR_exists": TOOLS_DIR.exists(),
    "CONFIG_FILE_exists": CONFIG_FILE.exists()
}, "A")
# #endregion

# カラー
COLORS = {
    "bg_main": "#0d0d12",
    "bg_sidebar": "#14141c",
    "bg_card": "#1c1c28",
    "bg_hover": "#2a2a3a",
    "bg_console": "#0a0a0f",
    "accent": "#8b5cf6",
    "accent_light": "#a78bfa",
    "accent_glow": "#7c3aed",
    "success": "#22c55e",
    "text_primary": "#f8fafc",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "text_console": "#22c55e",
    "border": "#334155",
    "step_done": "#22c55e",
    "step_current": "#8b5cf6",
    "step_pending": "#475569",
}

# ワークフローステップ
WORKFLOW_STEPS = [
    {"id": "1-1", "name": "ボーカルリムーブ", "desc": "ボーカルとインストに分離",
     "script": "separator.py", "input_type": "file",
     "input_hint": "音楽ファイル (WAV/MP3/FLAC)", "output_dir": "separated", 
     "optional": False, "custom_dialog": None},
    {"id": "1-2", "name": "ハモリ除去", "desc": "デュオ/ユニゾン曲のみ",
     "script": "vocal_cleaner.py", "input_type": "file",
     "input_hint": "ボーカルファイル", "output_dir": "input_parent/cleaned_output", 
     "optional": True, "custom_dialog": None},
    {"id": "2", "name": "データスライス", "desc": "RVC学習用に分割",
     "script": "rvc_slicer.py", "input_type": "folder",
     "input_hint": "ボーカルフォルダ", "output_dir": "sliced", 
     "optional": False, "custom_dialog": "slicer"},
    {"id": "3", "name": "ボーカルチェンジ", "desc": "RVCモデルで声質変換",
     "script": "voice_converter.py", "input_type": "custom",
     "input_hint": "変換対象ボーカル", "output_dir": "converted", 
     "optional": False, "custom_dialog": "converter"},
    {"id": "4", "name": "最終ミックス", "desc": "変換ボーカル + インスト",
     "script": "final_mixer.py", "input_type": "folder",
     "input_hint": "ボーカル + インスト", "output_dir": "output", 
     "optional": False, "custom_dialog": "mixer"},
]


class DnDCTk(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)


class SlicerDialog(ctk.CTkToplevel):
    """RVC用データスライサー設定ダイアログ（拡張版）"""
    
    def __init__(self, parent, input_folder, callback):
        super().__init__(parent)
        
        self.input_folder = input_folder  # 初期フォルダ（互換性のため）
        self.callback = callback
        self.preview_result = None
        self.input_files = []  # 複数ファイルリスト
        
        # ウィンドウ設定
        self.title("RVC Dataset Slicer")
        self.geometry("800x950")
        self.minsize(750, 850)
        self.configure(fg_color=COLORS["bg_main"])
        self.transient(parent)
        self.grab_set()
        
        # パラメータ初期値
        self.mode = ctk.StringVar(value="new")  # "new" or "append"
        self.model_name = ctk.StringVar(value="")
        self.threshold = ctk.DoubleVar(value=-40.0)
        self.min_length = ctk.DoubleVar(value=3.0)
        self.max_length = ctk.DoubleVar(value=10.0)
        self.min_silence = ctk.DoubleVar(value=0.3)
        
        # 既存モデル一覧
        self.existing_models = self._get_existing_models()
        self.selected_model = ctk.StringVar(value=self.existing_models[0] if self.existing_models else "")
        
        self._create_ui()
        
        # 初期フォルダにファイルがあれば追加
        if input_folder and os.path.isdir(input_folder):
            self._add_files_from_folder(input_folder)
    
    def _font(self, size, weight="normal"):
        return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)
    
    def _get_existing_models(self):
        """既存のRVCモデルフォルダ一覧を取得"""
        logs_dir = PROJECT_DIR / "RVC-beta0717" / "logs"
        if not logs_dir.exists():
            return []
        
        models = []
        for item in logs_dir.iterdir():
            if item.is_dir() and item.name != "mute":
                # 学習データがあるかチェック
                if (item / "0_gt_wavs").exists() or (item / "filelist.txt").exists():
                    models.append(item.name)
        return sorted(models)
    
    def _create_ui(self):
        # メインコンテナ
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=0, pady=0)
        
        # スクロール可能なフレーム
        scrollable = ctk.CTkScrollableFrame(main_container, fg_color="transparent")
        scrollable.pack(fill="both", expand=True, padx=10, pady=10)
        
        # ヘッダー
        ctk.CTkLabel(scrollable, text="RVC Dataset Slicer", font=self._font(20, "bold"),
                     text_color=COLORS["accent_light"]).pack(anchor="w", padx=10)
        ctk.CTkLabel(scrollable, text="高品質RVC学習用データセットを作成", font=self._font(11),
                     text_color=COLORS["text_muted"]).pack(anchor="w", padx=10, pady=(0, 15))
        
        # ===== モード選択 =====
        mode_frame = ctk.CTkFrame(scrollable, fg_color=COLORS["bg_card"], corner_radius=8)
        mode_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(mode_frame, text="モード", font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(padx=15, pady=(10, 5), anchor="w")
        
        mode_row = ctk.CTkFrame(mode_frame, fg_color="transparent")
        mode_row.pack(fill="x", padx=15, pady=(0, 10))
        
        ctk.CTkRadioButton(mode_row, text="新規作成", variable=self.mode, value="new",
                           font=self._font(12), text_color=COLORS["text_primary"],
                           fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                           command=self._on_mode_change).pack(side="left", padx=(0, 20))
        
        ctk.CTkRadioButton(mode_row, text="既存に追加", variable=self.mode, value="append",
                           font=self._font(12), text_color=COLORS["text_primary"],
                           fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                           command=self._on_mode_change).pack(side="left")
        
        # ===== 出力先設定 =====
        self.output_frame = ctk.CTkFrame(scrollable, fg_color=COLORS["bg_card"], corner_radius=8)
        self.output_frame.pack(fill="x", padx=10, pady=5)
        
        self._create_output_settings()
        
        # ===== 音声ファイル選択 =====
        files_frame = ctk.CTkFrame(scrollable, fg_color=COLORS["bg_card"], corner_radius=8)
        files_frame.pack(fill="x", padx=10, pady=5)
        
        files_header = ctk.CTkFrame(files_frame, fg_color="transparent")
        files_header.pack(fill="x", padx=15, pady=(10, 5))
        
        ctk.CTkLabel(files_header, text="音声ファイル（複数選択可）", font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(side="left")
        
        self.file_count_label = ctk.CTkLabel(files_header, text="0ファイル", font=self._font(11),
                                              text_color=COLORS["text_muted"])
        self.file_count_label.pack(side="right")
        
        # ファイルリスト表示エリア
        self.files_list_frame = ctk.CTkFrame(files_frame, fg_color=COLORS["bg_console"], 
                                              corner_radius=6, height=150)
        self.files_list_frame.pack(fill="x", padx=15, pady=5)
        
        # ファイルリスト（スクロール可能）
        self.files_listbox = ctk.CTkScrollableFrame(self.files_list_frame, fg_color="transparent",
                                                     height=120)
        self.files_listbox.pack(fill="both", expand=True, padx=5, pady=5)
        
        # ボタン行
        btn_row = ctk.CTkFrame(files_frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=15, pady=(5, 10))
        
        ctk.CTkButton(btn_row, text="+ ファイル追加", font=self._font(11),
                      fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                      width=120, height=30, corner_radius=15,
                      command=self._browse_files).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(btn_row, text="📁 フォルダから", font=self._font(11),
                      fg_color=COLORS["bg_hover"], hover_color=COLORS["border"],
                      width=120, height=30, corner_radius=15,
                      command=self._browse_folder).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(btn_row, text="クリア", font=self._font(11),
                      fg_color=COLORS["bg_hover"], hover_color="#ef4444",
                      width=80, height=30, corner_radius=15,
                      command=self._clear_files).pack(side="right")
        
        # 合計時間表示
        self.total_duration_label = ctk.CTkLabel(files_frame, text="", font=self._font(11),
                                                  text_color=COLORS["accent_light"])
        self.total_duration_label.pack(padx=15, pady=(0, 10), anchor="w")
        
        # ===== 分割パラメータ =====
        ctk.CTkLabel(scrollable, text="分割パラメータ", font=self._font(14, "bold"),
                     text_color=COLORS["text_primary"]).pack(anchor="w", padx=10, pady=(15, 5))
        
        self._create_slider_compact(scrollable, "無音閾値 (dB)", self.threshold, -50, -30,
                                     lambda v: f"{v:.0f} dB")
        self._create_slider_compact(scrollable, "最小長さ", self.min_length, 1, 5,
                                     lambda v: f"{v:.1f} 秒")
        self._create_slider_compact(scrollable, "最大長さ", self.max_length, 5, 15,
                                     lambda v: f"{v:.1f} 秒")
        self._create_slider_compact(scrollable, "無音判定長", self.min_silence, 0.1, 1.0,
                                     lambda v: f"{v:.1f} 秒")
        
        # ===== プレビュー結果 =====
        preview_frame = ctk.CTkFrame(scrollable, fg_color=COLORS["bg_card"], corner_radius=8)
        preview_frame.pack(fill="x", padx=10, pady=10)
        
        preview_header = ctk.CTkFrame(preview_frame, fg_color="transparent")
        preview_header.pack(fill="x", padx=15, pady=(10, 5))
        
        ctk.CTkLabel(preview_header, text="プレビュー", font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(side="left")
        
        ctk.CTkButton(preview_header, text="更新", font=self._font(10), width=60, height=24,
                      fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                      command=self._run_preview).pack(side="right")
        
        self.preview_text = ctk.CTkTextbox(preview_frame, fg_color=COLORS["bg_console"],
                                            text_color=COLORS["text_console"], font=("Consolas", 10),
                                            corner_radius=6, state="disabled", height=120)
        self.preview_text.pack(fill="x", padx=15, pady=(5, 15))
        
        # ===== ボタン =====
        btn_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=0, height=70)
        btn_frame.pack(fill="x", side="bottom")
        btn_frame.pack_propagate(False)
        
        btn_inner = ctk.CTkFrame(btn_frame, fg_color="transparent")
        btn_inner.pack(expand=True)
        
        ctk.CTkButton(btn_inner, text="キャンセル", font=self._font(12),
                      fg_color=COLORS["bg_hover"], hover_color=COLORS["border"],
                      width=120, height=40, corner_radius=20,
                      command=self._cancel).pack(side="left", padx=10)
        
        self.execute_btn = ctk.CTkButton(btn_inner, text="実行", font=self._font(14, "bold"),
                      fg_color=COLORS["success"], hover_color="#16a34a",
                      width=150, height=40, corner_radius=20, state="disabled",
                      command=self._execute)
        self.execute_btn.pack(side="left", padx=10)
    
    def _create_output_settings(self):
        """出力先設定UIを作成/更新"""
        for widget in self.output_frame.winfo_children():
            widget.destroy()
        
        ctk.CTkLabel(self.output_frame, text="出力先", font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(padx=15, pady=(10, 5), anchor="w")
        
        if self.mode.get() == "new":
            # 新規作成モード
            name_row = ctk.CTkFrame(self.output_frame, fg_color="transparent")
            name_row.pack(fill="x", padx=15, pady=(0, 5))
            
            ctk.CTkLabel(name_row, text="キャラクター名:", font=self._font(11),
                         text_color=COLORS["text_secondary"]).pack(side="left")
            
            self.name_entry = ctk.CTkEntry(name_row, textvariable=self.model_name,
                                            font=self._font(12), width=200,
                                            fg_color=COLORS["bg_console"],
                                            border_color=COLORS["border"],
                                            placeholder_text="例: natchi_v2")
            self.name_entry.pack(side="left", padx=10)
            self.name_entry.bind("<KeyRelease>", lambda e: self._update_output_path())
            
            self.output_path_label = ctk.CTkLabel(self.output_frame, text="", font=self._font(10),
                                                   text_color=COLORS["text_muted"])
            self.output_path_label.pack(padx=15, pady=(0, 10), anchor="w")
            self._update_output_path()
        else:
            # 既存に追加モード
            if self.existing_models:
                dropdown_row = ctk.CTkFrame(self.output_frame, fg_color="transparent")
                dropdown_row.pack(fill="x", padx=15, pady=(0, 10))
                
                ctk.CTkLabel(dropdown_row, text="追加先:", font=self._font(11),
                             text_color=COLORS["text_secondary"]).pack(side="left")
                
                dropdown = ctk.CTkOptionMenu(dropdown_row, values=self.existing_models,
                                              variable=self.selected_model, font=self._font(11),
                                              fg_color=COLORS["bg_console"],
                                              button_color=COLORS["accent"],
                                              button_hover_color=COLORS["accent_glow"],
                                              dropdown_fg_color=COLORS["bg_card"],
                                              width=200)
                dropdown.pack(side="left", padx=10)
            else:
                ctk.CTkLabel(self.output_frame, text="⚠ 既存のモデルが見つかりません",
                             font=self._font(11), text_color="#ef4444").pack(padx=15, pady=(0, 10), anchor="w")
    
    def _update_output_path(self):
        """出力パス表示を更新"""
        name = self.model_name.get().strip()
        if name:
            path = f"RVC-beta0717/logs/{name}/"
            self.output_path_label.configure(text=f"→ {path}")
        else:
            self.output_path_label.configure(text="")
        self._check_can_execute()
    
    def _on_mode_change(self):
        """モード変更時"""
        self._create_output_settings()
        self._check_can_execute()
    
    def _browse_files(self):
        """複数ファイル選択ダイアログ"""
        from tkinter import filedialog
        files = filedialog.askopenfilenames(
            title="音声ファイルを選択（複数可）",
            filetypes=[("Audio", "*.wav *.mp3 *.flac *.m4a *.ogg"), ("All", "*.*")])
        if files:
            for f in files:
                if f not in self.input_files:
                    self.input_files.append(f)
            self._update_files_list()
    
    def _browse_folder(self):
        """フォルダからファイルを追加"""
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="音声ファイルを含むフォルダを選択")
        if folder:
            self._add_files_from_folder(folder)
    
    def _add_files_from_folder(self, folder):
        """フォルダ内の音声ファイルを追加"""
        audio_extensions = ('.wav', '.mp3', '.flac', '.m4a', '.ogg')
        for f in os.listdir(folder):
            if f.lower().endswith(audio_extensions):
                full_path = os.path.join(folder, f)
                if full_path not in self.input_files:
                    self.input_files.append(full_path)
        self._update_files_list()
    
    def _remove_file(self, filepath):
        """ファイルを削除"""
        if filepath in self.input_files:
            self.input_files.remove(filepath)
            self._update_files_list()
    
    def _clear_files(self):
        """全ファイルをクリア"""
        self.input_files = []
        self._update_files_list()
    
    def _update_files_list(self):
        """ファイルリスト表示を更新"""
        # 既存のウィジェットをクリア
        for widget in self.files_listbox.winfo_children():
            widget.destroy()
        
        if not self.input_files:
            ctk.CTkLabel(self.files_listbox, text="ファイルをドラッグ＆ドロップ、または「ファイル追加」をクリック",
                         font=self._font(10), text_color=COLORS["text_muted"]).pack(pady=20)
        else:
            for filepath in self.input_files:
                row = ctk.CTkFrame(self.files_listbox, fg_color="transparent", height=28)
                row.pack(fill="x", pady=1)
                row.pack_propagate(False)
                
                filename = os.path.basename(filepath)
                # 長いファイル名は省略
                display_name = filename[:40] + "..." if len(filename) > 40 else filename
                
                ctk.CTkLabel(row, text="🎵", font=self._font(11)).pack(side="left", padx=(5, 5))
                ctk.CTkLabel(row, text=display_name, font=self._font(10),
                             text_color=COLORS["text_primary"]).pack(side="left", fill="x", expand=True)
                
                ctk.CTkButton(row, text="×", font=self._font(10), width=24, height=24,
                              fg_color="transparent", hover_color="#ef4444",
                              text_color=COLORS["text_muted"],
                              command=lambda f=filepath: self._remove_file(f)).pack(side="right", padx=5)
        
        # ファイル数更新
        self.file_count_label.configure(text=f"{len(self.input_files)}ファイル")
        self._update_total_duration()
        self._check_can_execute()
    
    def _update_total_duration(self):
        """合計時間を計算・表示"""
        if not self.input_files:
            self.total_duration_label.configure(text="")
            return
        
        # バックグラウンドで計算
        def calc():
            try:
                import librosa
                total = 0
                for f in self.input_files[:10]:  # 最初の10ファイルのみ
                    y, sr = librosa.load(f, sr=None, duration=None)
                    total += len(y) / sr
                
                if len(self.input_files) > 10:
                    # 残りは推定
                    avg = total / 10
                    total += avg * (len(self.input_files) - 10)
                
                mins = int(total // 60)
                secs = int(total % 60)
                self.after(0, lambda: self.total_duration_label.configure(
                    text=f"合計: 約{mins}分{secs}秒 {'✓ 20分以上' if total >= 1200 else '(推奨: 20分以上)'}",
                    text_color=COLORS["success"] if total >= 1200 else COLORS["accent_light"]))
            except:
                pass
        
        threading.Thread(target=calc, daemon=True).start()
    
    def _check_can_execute(self):
        """実行可能かチェック"""
        if not hasattr(self, 'execute_btn'):
            return  # ボタンがまだ作成されていない
        
        can_execute = len(self.input_files) > 0
        
        if self.mode.get() == "new":
            can_execute = can_execute and bool(self.model_name.get().strip())
        else:
            can_execute = can_execute and bool(self.selected_model.get())
        
        self.execute_btn.configure(state="normal" if can_execute else "disabled")
    
    def _create_slider_compact(self, parent, label, var, min_val, max_val, format_func):
        """コンパクトなスライダーを作成"""
        frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=8)
        frame.pack(fill="x", padx=10, pady=4)
        
        label_frame = ctk.CTkFrame(frame, fg_color="transparent")
        label_frame.pack(fill="x", padx=15, pady=(8, 0))
        
        ctk.CTkLabel(label_frame, text=label, font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(side="left")
        
        value_label = ctk.CTkLabel(label_frame, text=format_func(var.get()), font=self._font(12),
                                    text_color=COLORS["accent_light"])
        value_label.pack(side="right")
        
        slider = ctk.CTkSlider(frame, from_=min_val, to=max_val, variable=var,
                                fg_color=COLORS["border"], progress_color=COLORS["accent"],
                                button_color=COLORS["accent_light"], button_hover_color=COLORS["accent_glow"],
                                height=16)
        slider.pack(fill="x", padx=15, pady=(5, 10))
        
        def update_label(v):
            value_label.configure(text=format_func(float(v)))
        
        slider.configure(command=update_label)
    
    def _run_preview(self):
        if not self.input_files:
            return
        
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")
        self.preview_text.insert("end", "プレビュー中...\n")
        self.preview_text.configure(state="disabled")
        
        thread = threading.Thread(target=self._preview_thread)
        thread.daemon = True
        thread.start()
    
    def _preview_thread(self):
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            from rvc_slicer import AudioSlicer
            
            slicer = AudioSlicer(
                threshold=self.threshold.get(),
                min_length=self.min_length.get(),
                max_length=self.max_length.get(),
                min_silence=self.min_silence.get()
            )
            
            result_text = f"入力ファイル数: {len(self.input_files)}\n"
            result_text += "-" * 40 + "\n"
            
            total_chunks = 0
            
            for filepath in self.input_files[:3]:  # 最初の3ファイルのみ
                try:
                    preview = slicer.preview(filepath)
                    total_chunks += preview['chunk_count']
                    
                    filename = os.path.basename(filepath)
                    result_text += f"\n{filename[:30]}:\n"
                    result_text += f"  分割数: {preview['chunk_count']}個\n"
                except Exception as e:
                    result_text += f"\nエラー: {e}\n"
            
            if len(self.input_files) > 3:
                avg_chunks = total_chunks / min(3, len(self.input_files))
                estimated = int(avg_chunks * len(self.input_files))
                result_text += f"\n... 他 {len(self.input_files) - 3} ファイル\n"
                result_text += f"予想合計: 約 {estimated} ファイル\n"
            
            self.after(0, lambda: self._update_preview(result_text))
            
        except Exception as e:
            self.after(0, lambda: self._update_preview(f"エラー: {e}"))
    
    def _update_preview(self, text):
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")
        self.preview_text.insert("end", text)
        self.preview_text.configure(state="disabled")
    
    def _cancel(self):
        self.destroy()
    
    def _execute(self):
        # 出力先を決定
        if self.mode.get() == "new":
            target_name = self.model_name.get().strip()
            output_folder = str(PROJECT_DIR / "RVC-beta0717" / "logs" / target_name)
        else:
            target_name = self.selected_model.get()
            output_folder = str(PROJECT_DIR / "RVC-beta0717" / "logs" / target_name)
        
        params = {
            'threshold': self.threshold.get(),
            'min_length': self.min_length.get(),
            'max_length': self.max_length.get(),
            'min_silence': self.min_silence.get(),
            'mode': self.mode.get(),
            'model_name': target_name,
            'output_folder': output_folder,
            'input_files': self.input_files.copy()
        }
        self.destroy()
        self.callback(params)


class VocalChangeApp:
    def __init__(self):
        # #region agent log
        _debug_log("vocal_change_gui.py:588", "VocalChangeApp.__init__ entry", {}, "C")
        # #endregion
        
        try:
            # #region agent log
            _debug_log("vocal_change_gui.py:591", "Before DnDCTk()", {}, "C")
            # #endregion
            self.root = DnDCTk()
            # #region agent log
            _debug_log("vocal_change_gui.py:594", "DnDCTk() created successfully", {}, "C")
            # #endregion
        except Exception as e:
            # #region agent log
            _debug_log("vocal_change_gui.py:597", "DnDCTk() creation failed", {"error": str(e), "traceback": __import__("traceback").format_exc()}, "C")
            # #endregion
            raise
        
        try:
            self.root.title(APP_NAME)
            # #region agent log
            _debug_log("vocal_change_gui.py:602", "Window title set", {"APP_NAME": APP_NAME}, "C")
            # #endregion
        except Exception as e:
            # #region agent log
            _debug_log("vocal_change_gui.py:605", "Window title setting failed", {"error": str(e)}, "C")
            # #endregion
            raise
        
        # ウィンドウ設定を読み込み
        try:
            # #region agent log
            _debug_log("vocal_change_gui.py:610", "Before _load_window_settings", {"CONFIG_FILE": str(CONFIG_FILE)}, "D")
            # #endregion
            self._load_window_settings()
            # #region agent log
            _debug_log("vocal_change_gui.py:613", "_load_window_settings completed", {}, "D")
            # #endregion
        except Exception as e:
            # #region agent log
            _debug_log("vocal_change_gui.py:616", "_load_window_settings failed", {"error": str(e), "traceback": __import__("traceback").format_exc()}, "D")
            # #endregion
            raise
        
        self.root.minsize(900, 600)
        
        ctk.set_appearance_mode("dark")
        self.root.configure(fg_color=COLORS["bg_main"])
        
        # ウィンドウ終了時に設定を保存
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        
        self.current_step_index = 0
        self.step_status = {step["id"]: "pending" for step in WORKFLOW_STEPS}
        self.dropped_path = None
        self.is_processing = False
        self.step_widgets = {}
        self.process = None
        self.output_queue = queue.Queue()
        self.slicer_params = None
        
        # マーキーアニメーション用
        self.marquee_text = ""
        self.marquee_pos = 0
        self.marquee_running = False
        
        # ミキサー用：複数ファイル管理
        self.mixer_files = {}  # {"vocal_1": path, "vocal_2": path, "inst": path, ...}
        self.mixer_drop_zones = {}  # UIウィジェット参照
        self.mixer_frame = None  # ミキサー専用UIフレーム
        
        # スライサー用：インラインUI
        self.slicer_frame = None  # スライサー専用UIフレーム
        self.slicer_files = []  # 音声ファイルリスト
        self.slicer_mode = None  # "new" or "append"
        self.slicer_model_name = None
        self.slicer_selected_model = None
        self.slicer_existing_models = []
        
        # ボーカルチェンジ用：インラインUI
        self.converter_frame = None  # ボーカルチェンジ専用UIフレーム
        self.converter_model = None  # 選択されたモデル
        self.converter_input_file = None  # 変換対象ファイル
        self.converter_pitch = None  # ピッチシフト
        
        # アニメーション用
        self.transition_in_progress = False
        self.fade_alpha = 0.0
        
        self._create_ui()
    
    def _load_window_settings(self):
        """ウィンドウ位置・サイズ設定を読み込み"""
        try:
            # 読み込みはCONFIG_FILE（DATA_DIR）、書き込みはCONFIG_SAVE_FILE（PROJECT_DIR）
            config_file = CONFIG_FILE if hasattr(sys, '_MEIPASS') and CONFIG_FILE.exists() else CONFIG_SAVE_FILE
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                
                # ウィンドウ位置とサイズを復元
                width = settings.get('width', 1100)
                height = settings.get('height', 700)
                x = settings.get('x', None)
                y = settings.get('y', None)
                
                if x is not None and y is not None:
                    # 位置が画面内に収まるか確認
                    screen_width = self.root.winfo_screenwidth()
                    screen_height = self.root.winfo_screenheight()
                    
                    # 画面外の場合は中央に配置
                    if x < -100 or x > screen_width - 100:
                        x = (screen_width - width) // 2
                    if y < -50 or y > screen_height - 100:
                        y = (screen_height - height) // 2
                    
                    self.root.geometry(f"{width}x{height}+{x}+{y}")
                else:
                    self.root.geometry(f"{width}x{height}")
                
                return
        except Exception as e:
            print(f"[WARN] Could not load window settings: {e}")
        
        # デフォルト設定
        self.root.geometry(WINDOW_SIZE)
    
    def _save_window_settings(self):
        """ウィンドウ位置・サイズ設定を保存"""
        try:
            # configフォルダを作成（PROJECT_DIRに保存）
            CONFIG_SAVE_FILE.parent.mkdir(parents=True, exist_ok=True)
            
            # 現在のウィンドウ状態を取得
            geometry = self.root.geometry()
            # "1100x700+100+200" 形式からパース
            parts = geometry.replace('x', '+').split('+')
            
            settings = {
                'width': int(parts[0]),
                'height': int(parts[1]),
                'x': int(parts[2]) if len(parts) > 2 else 0,
                'y': int(parts[3]) if len(parts) > 3 else 0
            }
            
            with open(CONFIG_SAVE_FILE, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2)
            
            print(f"[INFO] Window settings saved")
        except Exception as e:
            print(f"[WARN] Could not save window settings: {e}")
    
    def _on_close(self):
        """ウィンドウ終了時の処理"""
        self._save_window_settings()
        self.root.destroy()
    
    def _create_menubar(self):
        """Spotifyスタイルのメニューバーを作成"""
        menubar = ctk.CTkFrame(self.root, fg_color=COLORS["bg_sidebar"], height=30, corner_radius=0)
        menubar.grid(row=0, column=0, columnspan=3, sticky="ew")
        menubar.grid_propagate(False)
        
        # メニューコンテナ
        menu_container = ctk.CTkFrame(menubar, fg_color="transparent")
        menu_container.pack(side="left", padx=10)
        
        # 各メニューボタンとドロップダウン
        self.menu_frames = {}
        
        menus = [
            ("ファイル", [
                ("📂 ファイルを開く", self._menu_open_file),
                ("📁 フォルダを開く", self._menu_open_folder),
                ("-", None),
                ("📁 出力フォルダを開く", lambda: self._menu_open_output("separated")),
                ("📁 変換済みフォルダ", lambda: self._menu_open_output("converted")),
                ("-", None),
                ("🚪 終了", self._on_close),
            ]),
            ("編集", [
                ("🔄 ワークフローをリセット", self._reset),
                ("-", None),
                ("⚙ 設定...", self._menu_settings),
            ]),
            ("表示", [
                ("🔍 コンソールを表示/非表示", self._menu_toggle_console),
                ("📊 GPU情報", self._check_gpu),
                ("-", None),
                ("🔄 表示を更新", self._update_display),
            ]),
            ("ヘルプ", [
                ("📖 使い方ガイド", self._menu_open_docs),
                ("📋 READMEを開く", self._menu_open_readme),
                ("-", None),
                ("ℹ️ バージョン情報", self._menu_about),
            ]),
        ]
        
        for menu_name, menu_items in menus:
            self._create_menu_button(menu_container, menu_name, menu_items)
    
    def _create_menu_button(self, parent, name, items):
        """メニューボタンとドロップダウンを作成"""
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(side="left")
        
        btn = ctk.CTkButton(btn_frame, text=name, font=self._font(11),
                            fg_color="transparent", hover_color=COLORS["bg_hover"],
                            text_color=COLORS["text_secondary"],
                            width=60, height=28, corner_radius=4)
        btn.pack()
        
        # ドロップダウンフレーム（最初は非表示）
        dropdown = ctk.CTkFrame(self.root, fg_color=COLORS["bg_card"], corner_radius=8,
                                border_width=1, border_color=COLORS["border"])
        
        for item_name, command in items:
            if item_name == "-":
                # セパレーター
                ctk.CTkFrame(dropdown, fg_color=COLORS["border"], height=1).pack(fill="x", padx=8, pady=4)
            else:
                item_btn = ctk.CTkButton(dropdown, text=item_name, font=self._font(11),
                                         fg_color="transparent", hover_color=COLORS["bg_hover"],
                                         text_color=COLORS["text_primary"], anchor="w",
                                         height=28, corner_radius=4,
                                         command=lambda c=command, d=dropdown: self._menu_item_click(c, d))
                item_btn.pack(fill="x", padx=4, pady=1)
        
        self.menu_frames[name] = {"button": btn, "dropdown": dropdown, "visible": False}
        
        btn.configure(command=lambda n=name: self._toggle_menu(n))
    
    def _toggle_menu(self, menu_name):
        """メニューの表示/非表示を切り替え"""
        # 他のメニューを閉じる
        for name, menu_data in self.menu_frames.items():
            if name != menu_name and menu_data["visible"]:
                menu_data["dropdown"].place_forget()
                menu_data["visible"] = False
        
        menu_data = self.menu_frames[menu_name]
        if menu_data["visible"]:
            menu_data["dropdown"].place_forget()
            menu_data["visible"] = False
        else:
            btn = menu_data["button"]
            x = btn.winfo_rootx() - self.root.winfo_rootx()
            y = btn.winfo_rooty() - self.root.winfo_rooty() + btn.winfo_height()
            menu_data["dropdown"].place(x=x, y=y)
            menu_data["dropdown"].lift()
            menu_data["visible"] = True
    
    def _menu_item_click(self, command, dropdown):
        """メニューアイテムがクリックされた"""
        dropdown.place_forget()
        for menu_data in self.menu_frames.values():
            menu_data["visible"] = False
        if command:
            command()
    
    def _menu_open_file(self):
        """ファイルを開く"""
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="ファイルを選択",
            filetypes=[("Audio", "*.wav *.mp3 *.flac *.m4a"), ("All", "*.*")])
        if path:
            self._handle_drop(path)
    
    def _menu_open_folder(self):
        """フォルダを開く"""
        from tkinter import filedialog
        path = filedialog.askdirectory(title="フォルダを選択")
        if path:
            self._handle_drop(path)
    
    def _menu_open_output(self, folder_type):
        """出力フォルダを開く"""
        folder = OUTPUT_DIR / folder_type
        if folder.exists():
            os.startfile(str(folder))
        else:
            self._log(f"[WARN] Folder not found: {folder}")
    
    def _menu_settings(self):
        """設定ダイアログを開く（将来実装）"""
        self._log("[INFO] Settings dialog - coming soon")
    
    def _menu_toggle_console(self):
        """コンソールの表示/非表示を切り替え（将来実装）"""
        self._log("[INFO] Toggle console - coming soon")
    
    def _menu_open_docs(self):
        """ドキュメントを開く"""
        docs_dir = PROJECT_DIR / "docs"
        if docs_dir.exists():
            os.startfile(str(docs_dir))
        else:
            self._log("[WARN] Docs folder not found")
    
    def _menu_open_readme(self):
        """READMEを開く"""
        readme = PROJECT_DIR / "README.md"
        if readme.exists():
            os.startfile(str(readme))
        else:
            self._log("[WARN] README.md not found")
    
    def _menu_about(self):
        """バージョン情報を表示"""
        self._log(f"\n{'='*30}")
        self._log("Vocal Change v2.3")
        self._log("RVC Vocal Conversion Tool")
        self._log("Powered by RVC-beta0717")
        self._log(f"{'='*30}")
    
    def _font(self, size, weight="normal"):
        return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)
    
    def _create_ui(self):
        # メニューバー用に2行構成
        self.root.grid_columnconfigure(0, weight=0, minsize=220)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_columnconfigure(2, weight=0, minsize=320)
        self.root.grid_rowconfigure(0, weight=0)  # メニューバー
        self.root.grid_rowconfigure(1, weight=1)  # メインコンテンツ
        
        self._create_menubar()
        self._create_sidebar()
        self._create_main()
        self._create_console()
        self._update_display()
    
    def _create_sidebar(self):
        sidebar = ctk.CTkFrame(self.root, fg_color=COLORS["bg_sidebar"], width=220, corner_radius=0)
        sidebar.grid(row=1, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        
        ctk.CTkLabel(sidebar, text="Vocal Change", font=self._font(18, "bold"),
                     text_color=COLORS["accent_light"]).pack(padx=15, pady=(15, 2), anchor="w")
        ctk.CTkLabel(sidebar, text="Workflow", font=self._font(11),
                     text_color=COLORS["text_muted"]).pack(padx=15, anchor="w")
        
        ctk.CTkFrame(sidebar, fg_color=COLORS["border"], height=1).pack(fill="x", padx=15, pady=12)
        
        steps_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        steps_frame.pack(fill="both", expand=True, padx=10)
        
        for i, step in enumerate(WORKFLOW_STEPS):
            self._create_step_row(steps_frame, step, i)
        
        ctk.CTkButton(sidebar, text="Reset", font=self._font(11),
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                      height=32, corner_radius=6, command=self._reset).pack(fill="x", padx=15, pady=(10, 15))
    
    def _create_step_row(self, parent, step, index):
        row = ctk.CTkFrame(parent, fg_color="transparent", height=58, cursor="hand2")
        row.pack(fill="x", pady=2)
        row.pack_propagate(False)
        
        num = ctk.CTkLabel(row, text=step["id"], font=self._font(10, "bold"),
                           text_color=COLORS["step_pending"], width=40)
        num.pack(side="left", padx=(5, 0))
        
        text_frame = ctk.CTkFrame(row, fg_color="transparent")
        text_frame.pack(side="left", fill="both", expand=True, padx=(8, 5))
        
        name = ctk.CTkLabel(text_frame, text=step["name"], font=self._font(12),
                            text_color=COLORS["text_secondary"], anchor="w")
        name.pack(fill="x", pady=(8, 0))
        
        desc_text = step["desc"] + (" (skip可)" if step["optional"] else "")
        desc = ctk.CTkLabel(text_frame, text=desc_text, font=self._font(9),
                            text_color=COLORS["text_muted"], anchor="w")
        desc.pack(fill="x")
        
        def on_click(e, idx=index):
            self._goto_step(idx)
        
        def on_enter(e):
            if index != self.current_step_index:
                row.configure(fg_color=COLORS["bg_hover"])
        
        def on_leave(e):
            if index != self.current_step_index:
                row.configure(fg_color="transparent")
        
        for widget in [row, num, text_frame, name, desc]:
            widget.bind("<Button-1>", on_click)
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
        
        self.step_widgets[step["id"]] = {"row": row, "num": num, "name": name, "desc": desc}
    
    def _create_main(self):
        self.content_frame = ctk.CTkFrame(self.root, fg_color=COLORS["bg_main"], corner_radius=0)
        self.content_frame.grid(row=1, column=1, sticky="nsew")
        
        # 通常モード用のcenterフレーム
        self.center_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.center_frame.place(relx=0.5, rely=0.45, anchor="center")
        
        center = self.center_frame  # 既存コードとの互換性
        
        self.step_num = ctk.CTkLabel(center, text="STEP 1-1", font=self._font(12),
                                      text_color=COLORS["accent"])
        self.step_num.pack()
        
        self.title = ctk.CTkLabel(center, text="", font=self._font(28, "bold"),
                                   text_color=COLORS["text_primary"])
        self.title.pack(pady=(3, 8))
        
        self.desc_label = ctk.CTkLabel(center, text="", font=self._font(12),
                                        text_color=COLORS["text_secondary"])
        self.desc_label.pack(pady=(0, 15))
        
        self.drop_frame = ctk.CTkFrame(center, fg_color=COLORS["bg_card"], corner_radius=12,
                                        width=380, height=140, border_width=2,
                                        border_color=COLORS["border"])
        self.drop_frame.pack(pady=8)
        self.drop_frame.pack_propagate(False)
        
        drop_inner = ctk.CTkFrame(self.drop_frame, fg_color="transparent")
        drop_inner.pack(expand=True)
        
        self.drop_icon = ctk.CTkLabel(drop_inner, text="[+]", font=self._font(24))
        self.drop_icon.pack()
        
        # マーキー用Canvas（ピクセル単位のスムーズスクロール）
        self.marquee_canvas = ctk.CTkCanvas(drop_inner, width=320, height=22, 
                                             bg=COLORS["bg_card"], highlightthickness=0)
        self.marquee_canvas.pack()
        
        # 通常のラベル（短いファイル名用）
        self.drop_text = ctk.CTkLabel(drop_inner, text="ファイルをドロップ", font=self._font(13),
                                       text_color=COLORS["text_secondary"])
        self.drop_text.pack()
        
        # 最初はラベルを表示、Canvasは非表示
        self.marquee_canvas.pack_forget()
        
        self.drop_hint = ctk.CTkLabel(drop_inner, text="", font=self._font(10),
                                       text_color=COLORS["text_muted"])
        self.drop_hint.pack()
        
        ctk.CTkButton(drop_inner, text="Browse", font=self._font(10),
                      fg_color="transparent", border_width=1, border_color=COLORS["border"],
                      hover_color=COLORS["bg_hover"], width=80, height=24, corner_radius=12,
                      command=self._browse).pack(pady=(5, 0))
        
        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind("<<Drop>>", self._on_drop)
        
        self.progress = ctk.CTkProgressBar(center, progress_color=COLORS["accent"],
                                            fg_color=COLORS["bg_card"], width=350, height=5)
        self.progress.set(0)
        
        self.status = ctk.CTkLabel(center, text="", font=self._font(11),
                                    text_color=COLORS["text_secondary"])
        
        self.btn_frame = ctk.CTkFrame(center, fg_color="transparent")
        self.btn_frame.pack(pady=10)
        
        self.exec_btn = ctk.CTkButton(self.btn_frame, text="Execute", font=self._font(13, "bold"),
                                       fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                                       height=40, width=120, corner_radius=20, command=self._execute)
        
        self.skip_btn = ctk.CTkButton(self.btn_frame, text="Skip", font=self._font(12),
                                       fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                                       height=40, width=80, corner_radius=20, command=self._skip)
    
    def _create_mixer_ui(self, step_id):
        """ミキサー専用UI（複数ファイル入力）を作成"""
        # 既存のミキサーフレームがあれば削除
        if self.mixer_frame:
            self.mixer_frame.destroy()
            self.mixer_frame = None
        
        # ミキサー用データをリセット
        self.mixer_files = {}
        self.mixer_drop_zones = {}
        
        # ミキサーフレームを作成（初期位置は画面外）
        self.mixer_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.mixer_frame.place(relx=0.5, rely=1.5, anchor="center")  # 画面外で要素を構築
        
        # タイトル
        step = WORKFLOW_STEPS[self.current_step_index]
        ctk.CTkLabel(self.mixer_frame, text=f"STEP {step['id']}", font=self._font(12),
                     text_color=COLORS["accent"]).pack()
        ctk.CTkLabel(self.mixer_frame, text=step["name"], font=self._font(24, "bold"),
                     text_color=COLORS["text_primary"]).pack(pady=(3, 5))
        
        # 説明文
        if step_id == "3-1":
            desc = "ボーカル + インストを合成（複数ボーカル対応）"
        else:
            desc = "CDクオリティ3トラック合成（複数ボーカル対応）"
        ctk.CTkLabel(self.mixer_frame, text=desc, font=self._font(11),
                     text_color=COLORS["text_secondary"]).pack(pady=(0, 15))
        
        # ドロップゾーンコンテナ
        zones_container = ctk.CTkFrame(self.mixer_frame, fg_color="transparent")
        zones_container.pack(fill="x", pady=5)
        
        # 初期ドロップゾーン（ボーカル1 + インスト）
        self._add_drop_zone(zones_container, "vocal_1", "🎤 ボーカル 1", is_required=True)
        self._add_drop_zone(zones_container, "inst", "🎵 インスト", is_required=True)
        
        # ボーカル追加ボタン
        self.mixer_zones_container = zones_container
        self.mixer_vocal_count = 1
        
        add_btn_frame = ctk.CTkFrame(self.mixer_frame, fg_color="transparent")
        add_btn_frame.pack(pady=8)
        
        self.add_vocal_btn = ctk.CTkButton(add_btn_frame, text="+ ボーカル追加", font=self._font(11),
                                            fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                                            border_width=1, border_color=COLORS["border"],
                                            height=28, width=130, corner_radius=14,
                                            command=self._add_vocal_zone)
        self.add_vocal_btn.pack()
        
        # 実行ボタン
        mixer_btn_frame = ctk.CTkFrame(self.mixer_frame, fg_color="transparent")
        mixer_btn_frame.pack(pady=15)
        
        self.mixer_exec_btn = ctk.CTkButton(mixer_btn_frame, text="Mix", font=self._font(13, "bold"),
                                             fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                                             height=40, width=120, corner_radius=20, state="disabled",
                                             command=self._execute_mixer)
        self.mixer_exec_btn.pack(side="left", padx=5)
        
        if step["optional"]:
            ctk.CTkButton(mixer_btn_frame, text="Skip", font=self._font(12),
                         fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                         height=40, width=80, corner_radius=20, command=self._skip).pack(side="left", padx=5)
        
        # プログレスバーとステータス（後で表示）
        self.mixer_progress = ctk.CTkProgressBar(self.mixer_frame, progress_color=COLORS["accent"],
                                                  fg_color=COLORS["bg_card"], width=350, height=5)
        self.mixer_progress.set(0)
        self.mixer_status = ctk.CTkLabel(self.mixer_frame, text="", font=self._font(11),
                                          text_color=COLORS["text_secondary"])
    
    def _add_drop_zone(self, parent, zone_id, label, is_required=True):
        """個別のドロップゾーンを追加"""
        zone_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=10,
                                   width=350, height=60, border_width=1,
                                   border_color=COLORS["border"])
        zone_frame.pack(pady=4)
        zone_frame.pack_propagate(False)
        
        inner = ctk.CTkFrame(zone_frame, fg_color="transparent")
        inner.pack(expand=True, fill="both", padx=12)
        
        # 左側: ラベル
        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left", fill="y", expand=False)
        
        label_text = label + (" *" if is_required else " (任意)")
        label_widget = ctk.CTkLabel(left, text=label_text, font=self._font(12, "bold"),
                                     text_color=COLORS["text_primary"])
        label_widget.pack(anchor="w", pady=(12, 0))
        
        file_label = ctk.CTkLabel(left, text="ファイルをドロップ", font=self._font(10),
                                   text_color=COLORS["text_muted"])
        file_label.pack(anchor="w")
        
        # 右側: ブラウズボタン
        browse_btn = ctk.CTkButton(inner, text="📁", font=self._font(14),
                                    fg_color="transparent", hover_color=COLORS["bg_hover"],
                                    width=36, height=36, corner_radius=8,
                                    command=lambda zid=zone_id: self._browse_for_zone(zid))
        browse_btn.pack(side="right", pady=10)
        
        # ドラッグ&ドロップ設定
        zone_frame.drop_target_register(DND_FILES)
        zone_frame.dnd_bind("<<Drop>>", lambda e, zid=zone_id: self._on_zone_drop(e, zid))
        
        # 参照を保存
        self.mixer_drop_zones[zone_id] = {
            "frame": zone_frame,
            "file_label": file_label,
            "label_widget": label_widget,
            "is_required": is_required
        }
    
    def _add_vocal_zone(self):
        """ボーカルゾーンを追加（最大5個まで）"""
        if self.mixer_vocal_count >= 5:
            return
        
        self.mixer_vocal_count += 1
        zone_id = f"vocal_{self.mixer_vocal_count}"
        
        # instゾーンの前に挿入するため、一度instを削除して再追加
        if "inst" in self.mixer_drop_zones:
            inst_data = self.mixer_files.get("inst")
            self.mixer_drop_zones["inst"]["frame"].destroy()
            del self.mixer_drop_zones["inst"]
        
        self._add_drop_zone(self.mixer_zones_container, zone_id, f"🎤 ボーカル {self.mixer_vocal_count}", is_required=False)
        self._add_drop_zone(self.mixer_zones_container, "inst", "🎵 インスト", is_required=True)
        
        # instのファイルを復元
        if inst_data:
            self.mixer_files["inst"] = inst_data
            self._update_zone_display("inst", inst_data)
        
        # 5個になったらボタン無効化
        if self.mixer_vocal_count >= 5:
            self.add_vocal_btn.configure(state="disabled")
        
        self._log(f"Added vocal track {self.mixer_vocal_count}")
    
    def _browse_for_zone(self, zone_id):
        """特定のゾーン用にファイルを選択"""
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="音声ファイルを選択",
            filetypes=[("Audio", "*.wav *.mp3 *.flac *.m4a *.ogg *.wma"), ("All", "*.*")])
        if path:
            self._set_zone_file(zone_id, path)
    
    def _on_zone_drop(self, event, zone_id):
        """ゾーンにファイルがドロップされた"""
        path = event.data.strip('{}')
        if os.path.isfile(path):
            # ファイル検証
            is_valid, error_msg = validate_audio_file(path, check_content=False)
            if not is_valid:
                self._log(f"[ERROR] Invalid file for {zone_id}: {error_msg}")
                return
            self._set_zone_file(zone_id, path)
    
    def _set_zone_file(self, zone_id, path):
        """ゾーンにファイルを設定"""
        self.mixer_files[zone_id] = path
        self._update_zone_display(zone_id, path)
        self._check_mixer_ready()
        self._log(f"Set {zone_id}: {os.path.basename(path)}")
    
    def _update_zone_display(self, zone_id, path):
        """ゾーンの表示を更新"""
        if zone_id not in self.mixer_drop_zones:
            return
        
        zone = self.mixer_drop_zones[zone_id]
        name = os.path.basename(path)
        
        # ファイル名が長い場合は省略
        if len(name) > 30:
            name = name[:27] + "..."
        
        zone["file_label"].configure(text=name, text_color=COLORS["accent_light"])
        zone["frame"].configure(border_color=COLORS["accent"])
    
    def _check_mixer_ready(self):
        """必須ファイルが揃っているかチェック"""
        # 必須: vocal_1, inst
        required = ["vocal_1", "inst"]
        ready = all(self.mixer_files.get(r) for r in required)
        
        if ready:
            self.mixer_exec_btn.configure(state="normal")
        else:
            self.mixer_exec_btn.configure(state="disabled")
    
    def _execute_mixer(self):
        """ミキサー処理を実行"""
        if not self._check_mixer_ready():
            return
        
        self.is_processing = True
        self.mixer_exec_btn.configure(state="disabled", text="...")
        self.add_vocal_btn.configure(state="disabled")
        
        self.mixer_progress.pack(pady=5)
        self.mixer_status.pack()
        self.mixer_progress.set(0)
        self.mixer_status.configure(text="Mixing...", text_color=COLORS["text_secondary"])
        
        step = WORKFLOW_STEPS[self.current_step_index]
        self._log(f"\n{'='*30}")
        self._log(f"Start: {step['name']}")
        
        # ファイル情報をログ
        vocals = [p for k, p in self.mixer_files.items() if k.startswith("vocal_") and p]
        self._log(f"Vocals: {len(vocals)}")
        for v in vocals:
            self._log(f"  - {os.path.basename(v)}")
        if self.mixer_files.get("inst"):
            self._log(f"Inst: {os.path.basename(self.mixer_files['inst'])}")
        
        thread = threading.Thread(target=self._run_mixer_tool)
        thread.daemon = True
        thread.start()
        
        self._animate_mixer()
        self._poll()
    
    def _animate_mixer(self):
        """ミキサー用プログレスアニメーション（改善版）"""
        if self.is_processing:
            v = self.mixer_progress.get()
            if v < 0.9:
                # よりスムーズな進捗表示
                increment = max(0.001, (0.9 - v) * 0.01)
                self.mixer_progress.set(min(0.9, v + increment))
            self.root.after(50, self._animate_mixer)  # 更新間隔を短縮
    
    def _run_mixer_tool(self):
        """ミキサースクリプトを実行"""
        try:
            step = WORKFLOW_STEPS[self.current_step_index]
            script = TOOLS_DIR / step["script"]
            script_name = step["script"]
            
            # コマンドライン引数を構築
            args = []
            # ボーカルファイルを追加
            for key, path in sorted(self.mixer_files.items()):
                if key.startswith("vocal_") and path:
                    args.extend(["--vocal", path])
            
            # インストファイルを追加
            if self.mixer_files.get("inst"):
                args.extend(["--inst", self.mixer_files["inst"]])
            
            # EXE化時は直接インポートして実行
            if getattr(sys, 'frozen', False):
                try:
                    from tool_runner import run_tool_direct
                except ImportError:
                    # tool_runnerが見つからない場合のフォールバック
                    self.output_queue.put("[ERROR] tool_runner module not found")
                    self.root.after(0, lambda: self._on_mixer_error("tool_runner module not found"))
                    return
                
                def run_in_thread():
                    try:
                        return_code = run_tool_direct(
                            script_name,
                            args,
                            self.output_queue,
                            TOOLS_DIR
                        )
                        self.root.after(0, lambda: self._on_mixer_done(return_code))
                    except Exception as e:
                        self.output_queue.put(f"[ERROR] {e}")
                        import traceback
                        self.output_queue.put(traceback.format_exc())
                        self.root.after(0, lambda: self._on_mixer_error(str(e)))
                
                thread = threading.Thread(target=run_in_thread)
                thread.daemon = True
                thread.start()
            else:
                # 通常実行時はsubprocessを使用
                try:
                    from tool_runner import run_tool_subprocess
                except ImportError:
                    # フォールバック：直接subprocessを使用
                    python_exe = sys.executable
                    env = os.environ.copy()
                    env["PYTHONUNBUFFERED"] = "1"
                    env["VOCAL_CHANGE_GUI"] = "1"
                    
                    cmd = [python_exe, "-u", str(script)] + args
                    self.process = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        cwd=str(script.parent),
                        encoding="utf-8",
                        errors="replace",
                        env=env,
                        bufsize=1
                    )
                    
                    def read_output():
                        for line in iter(self.process.stdout.readline, ''):
                            if line:
                                self.output_queue.put(line.rstrip())
                        self.process.wait()
                        self.root.after(0, lambda: self._on_mixer_done(self.process.returncode))
                    
                    thread = threading.Thread(target=read_output)
                    thread.daemon = True
                    thread.start()
                    return
                
                self.process = run_tool_subprocess(
                    script,
                    args,
                    self.output_queue
                )
                
                def read_output():
                    for line in iter(self.process.stdout.readline, ''):
                        if line:
                            self.output_queue.put(line.rstrip())
                    self.process.wait()
                    self.root.after(0, lambda: self._on_mixer_done(self.process.returncode))
                
                thread = threading.Thread(target=read_output)
                thread.daemon = True
                thread.start()
            
        except Exception as e:
            self.output_queue.put(f"[ERROR] {e}")
            import traceback
            self.output_queue.put(traceback.format_exc())
            self.root.after(0, lambda: self._on_mixer_error(str(e)))
    
    def _on_mixer_done(self, code):
        """ミキサー処理完了"""
        self.is_processing = False
        self.mixer_progress.set(1.0)
        step = WORKFLOW_STEPS[self.current_step_index]
        
        if code == 0:
            self.step_status[step["id"]] = "done"
            self._log(f"[SUCCESS] Done!")
            
            self.mixer_status.configure(text="Complete!", text_color=COLORS["success"])
            self.mixer_exec_btn.configure(state="normal", text="Open & Next", fg_color=COLORS["success"],
                                           command=self._mixer_open_next)
        else:
            self._log(f"[ERROR] Failed (code: {code})")
            self.mixer_status.configure(text="Error", text_color="#ef4444")
            self.mixer_exec_btn.configure(state="normal", text="Retry", fg_color="#ef4444",
                                           command=self._retry_mixer)
    
    def _on_mixer_error(self, msg):
        """ミキサーエラー"""
        self.is_processing = False
        self.mixer_status.configure(text="Error", text_color="#ef4444")
        self.mixer_exec_btn.configure(state="normal", text="Retry", fg_color="#ef4444",
                                       command=self._retry_mixer)
    
    def _retry_mixer(self):
        """ミキサーリトライ"""
        self.mixer_progress.pack_forget()
        self.mixer_status.pack_forget()
        self.mixer_exec_btn.configure(text="Mix", fg_color=COLORS["accent"])
        self.add_vocal_btn.configure(state="normal" if self.mixer_vocal_count < 5 else "disabled")
        self._check_mixer_ready()
    
    def _mixer_open_next(self):
        """ミキサー完了後、出力フォルダを開いて次へ"""
        # 最初のボーカルファイルの親フォルダを開く
        if self.mixer_files.get("vocal_1"):
            folder = os.path.dirname(self.mixer_files["vocal_1"])
            if os.path.exists(folder):
                os.startfile(folder)
        self._next_step()
    
    # ==================== スライサーインラインUI ====================
    
    def _create_slicer_ui(self):
        """データスライス専用UI（メイン画面に直接表示）"""
        # 既存のスライサーフレームがあれば削除
        if self.slicer_frame:
            self.slicer_frame.destroy()
            self.slicer_frame = None
        
        # データをリセット
        self.slicer_files = []
        self.slicer_mode = ctk.StringVar(value="new")
        self.slicer_model_name = ctk.StringVar(value="")
        self.slicer_selected_model = ctk.StringVar(value="")
        
        # 既存モデルを検索
        logs_dir = PROJECT_DIR / "RVC-beta0717" / "logs"
        if logs_dir.exists():
            self.slicer_existing_models = [
                d.name for d in logs_dir.iterdir()
                if d.is_dir() and (d / "0_gt_wavs").exists()
            ]
        else:
            self.slicer_existing_models = []
        
        # スライサーフレームを作成（初期位置は画面外）
        self.slicer_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.slicer_frame.place(relx=0.5, rely=1.5, anchor="center")  # 画面外で要素を構築
        
        # === ヘッダー ===
        step = WORKFLOW_STEPS[self.current_step_index]
        ctk.CTkLabel(self.slicer_frame, text=f"STEP {step['id']}", font=self._font(12),
                     text_color=COLORS["accent"]).pack()
        ctk.CTkLabel(self.slicer_frame, text=step["name"], font=self._font(24, "bold"),
                     text_color=COLORS["text_primary"]).pack(pady=(3, 5))
        ctk.CTkLabel(self.slicer_frame, text="RVC学習用データセットを作成", font=self._font(11),
                     text_color=COLORS["text_secondary"]).pack(pady=(0, 15))
        
        # === モード選択 ===
        mode_frame = ctk.CTkFrame(self.slicer_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        mode_frame.pack(fill="x", pady=5, padx=20)
        
        mode_inner = ctk.CTkFrame(mode_frame, fg_color="transparent")
        mode_inner.pack(pady=12, padx=15)
        
        ctk.CTkRadioButton(mode_inner, text="🆕 新規作成", variable=self.slicer_mode, value="new",
                           font=self._font(13), text_color=COLORS["text_primary"],
                           fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                           command=self._on_slicer_mode_change).pack(side="left", padx=(0, 30))
        
        append_btn = ctk.CTkRadioButton(mode_inner, text="📁 既存に追加", variable=self.slicer_mode, value="append",
                           font=self._font(13), text_color=COLORS["text_primary"],
                           fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                           command=self._on_slicer_mode_change)
        append_btn.pack(side="left")
        
        if not self.slicer_existing_models:
            append_btn.configure(state="disabled")
        
        # === 出力先設定（動的） ===
        self.slicer_output_frame = ctk.CTkFrame(self.slicer_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        self.slicer_output_frame.pack(fill="x", pady=5, padx=20)
        self._update_slicer_output_ui()
        
        # === ファイルリスト ===
        files_frame = ctk.CTkFrame(self.slicer_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        files_frame.pack(fill="x", pady=5, padx=20)
        
        files_header = ctk.CTkFrame(files_frame, fg_color="transparent")
        files_header.pack(fill="x", padx=15, pady=(10, 5))
        
        ctk.CTkLabel(files_header, text="🎤 ボーカルファイル", font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(side="left")
        
        self.slicer_duration_label = ctk.CTkLabel(files_header, text="合計: 0分", font=self._font(11),
                                                   text_color=COLORS["text_muted"])
        self.slicer_duration_label.pack(side="right")
        
        # ファイルリスト表示エリア
        self.slicer_files_frame = ctk.CTkFrame(files_frame, fg_color=COLORS["bg_console"],
                                                 corner_radius=6, height=120)
        self.slicer_files_frame.pack(fill="x", padx=10, pady=5)
        self.slicer_files_frame.pack_propagate(False)
        
        self.slicer_files_scroll = ctk.CTkScrollableFrame(self.slicer_files_frame, fg_color="transparent")
        self.slicer_files_scroll.pack(fill="both", expand=True)
        
        # 空状態のラベル
        self.slicer_empty_label = ctk.CTkLabel(self.slicer_files_scroll, text="ファイルを追加してください",
                                                font=self._font(11), text_color=COLORS["text_muted"])
        self.slicer_empty_label.pack(pady=30)
        
        # ファイル追加ボタン
        btn_row = ctk.CTkFrame(files_frame, fg_color="transparent")
        btn_row.pack(pady=10)
        
        ctk.CTkButton(btn_row, text="+ ファイル追加", font=self._font(11),
                     fg_color=COLORS["bg_hover"], hover_color=COLORS["border"],
                     height=28, width=110, corner_radius=14,
                     command=self._slicer_add_files).pack(side="left", padx=5)
        
        ctk.CTkButton(btn_row, text="📁 フォルダから", font=self._font(11),
                     fg_color=COLORS["bg_hover"], hover_color=COLORS["border"],
                     height=28, width=110, corner_radius=14,
                     command=self._slicer_add_folder).pack(side="left", padx=5)
        
        # === 実行ボタン ===
        exec_frame = ctk.CTkFrame(self.slicer_frame, fg_color="transparent")
        exec_frame.pack(pady=15)
        
        self.slicer_exec_btn = ctk.CTkButton(exec_frame, text="データセット生成", font=self._font(13, "bold"),
                                              fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                                              height=40, width=160, corner_radius=20, state="disabled",
                                              command=self._execute_slicer)
        self.slicer_exec_btn.pack(side="left", padx=5)
        
        # プログレスバーとステータス（後で表示）
        self.slicer_progress = ctk.CTkProgressBar(self.slicer_frame, progress_color=COLORS["accent"],
                                                   fg_color=COLORS["bg_card"], width=350, height=5)
        self.slicer_progress.set(0)
        self.slicer_status = ctk.CTkLabel(self.slicer_frame, text="", font=self._font(11),
                                           text_color=COLORS["text_secondary"])
    
    def _on_slicer_mode_change(self):
        """スライサーモード変更時"""
        self._update_slicer_output_ui()
        self._check_slicer_ready()
    
    def _update_slicer_output_ui(self):
        """出力先UIを更新"""
        # 既存のウィジェットをクリア
        for widget in self.slicer_output_frame.winfo_children():
            widget.destroy()
        
        inner = ctk.CTkFrame(self.slicer_output_frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=12)
        
        if self.slicer_mode.get() == "new":
            ctk.CTkLabel(inner, text="キャラクター名:", font=self._font(11),
                         text_color=COLORS["text_secondary"]).pack(side="left")
            
            name_entry = ctk.CTkEntry(inner, textvariable=self.slicer_model_name,
                                       font=self._font(12), width=180,
                                       fg_color=COLORS["bg_console"],
                                       border_color=COLORS["border"],
                                       placeholder_text="例: natchi_v2")
            name_entry.pack(side="left", padx=10)
            name_entry.bind("<KeyRelease>", lambda e: self._check_slicer_ready())
        else:
            ctk.CTkLabel(inner, text="追加先:", font=self._font(11),
                         text_color=COLORS["text_secondary"]).pack(side="left")
            
            if self.slicer_existing_models:
                self.slicer_selected_model.set(self.slicer_existing_models[0])
                dropdown = ctk.CTkOptionMenu(inner, values=self.slicer_existing_models,
                                              variable=self.slicer_selected_model, font=self._font(11),
                                              fg_color=COLORS["bg_console"],
                                              button_color=COLORS["accent"],
                                              button_hover_color=COLORS["accent_glow"],
                                              dropdown_fg_color=COLORS["bg_card"],
                                              width=180)
                dropdown.pack(side="left", padx=10)
    
    def _slicer_add_files(self):
        """ファイル選択ダイアログで追加"""
        from tkinter import filedialog
        paths = filedialog.askopenfilenames(
            title="音声ファイルを選択",
            filetypes=[("Audio", "*.wav *.mp3 *.flac *.m4a *.ogg *.wma"), ("All", "*.*")])
        if paths:
            self.slicer_files.extend(paths)
            self._update_slicer_files_list()
            self._check_slicer_ready()
    
    def _slicer_add_folder(self):
        """フォルダ内の音声ファイルを追加"""
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="音声フォルダを選択")
        if folder:
            audio_extensions = ('.wav', '.mp3', '.flac', '.m4a', '.ogg', '.wma')
            files = [os.path.join(folder, f) for f in os.listdir(folder)
                     if f.lower().endswith(audio_extensions)]
            if files:
                self.slicer_files.extend(files)
                self._update_slicer_files_list()
                self._check_slicer_ready()
                self._log(f"Added {len(files)} files from folder")
    
    def _update_slicer_files_list(self):
        """ファイルリスト表示を更新"""
        # 既存をクリア
        for widget in self.slicer_files_scroll.winfo_children():
            widget.destroy()
        
        if not self.slicer_files:
            self.slicer_empty_label = ctk.CTkLabel(self.slicer_files_scroll, text="ファイルを追加してください",
                                                    font=self._font(11), text_color=COLORS["text_muted"])
            self.slicer_empty_label.pack(pady=30)
            self.slicer_duration_label.configure(text="合計: 0分")
            return
        
        # ファイルを表示
        for i, filepath in enumerate(self.slicer_files):
            row = ctk.CTkFrame(self.slicer_files_scroll, fg_color="transparent")
            row.pack(fill="x", padx=5, pady=2)
            
            filename = os.path.basename(filepath)
            if len(filename) > 35:
                filename = filename[:32] + "..."
            
            ctk.CTkLabel(row, text=f"{i+1}. {filename}", font=self._font(10),
                         text_color=COLORS["text_secondary"]).pack(side="left")
            
            remove_btn = ctk.CTkButton(row, text="×", font=self._font(10),
                                        fg_color="transparent", hover_color=COLORS["bg_hover"],
                                        width=20, height=20, corner_radius=4,
                                        command=lambda idx=i: self._slicer_remove_file(idx))
            remove_btn.pack(side="right")
        
        # 合計時間を計算（バックグラウンドで）
        self._calculate_slicer_duration()
    
    def _slicer_remove_file(self, index):
        """ファイルを削除"""
        if 0 <= index < len(self.slicer_files):
            del self.slicer_files[index]
            self._update_slicer_files_list()
            self._check_slicer_ready()
    
    def _calculate_slicer_duration(self):
        """合計時間を計算"""
        def calc():
            total_sec = 0
            for filepath in self.slicer_files:
                try:
                    import librosa
                    duration = librosa.get_duration(path=filepath)
                    total_sec += duration
                except:
                    pass
            
            minutes = total_sec / 60
            if minutes >= 20:
                text = f"✓ 合計: {minutes:.1f}分"
                color = COLORS["success"]
            else:
                text = f"合計: {minutes:.1f}分 (20分以上推奨)"
                color = COLORS["text_muted"]
            
            self.root.after(0, lambda: self.slicer_duration_label.configure(text=text, text_color=color))
        
        thread = threading.Thread(target=calc, daemon=True)
        thread.start()
    
    def _check_slicer_ready(self):
        """実行可能かチェック"""
        ready = False
        
        if self.slicer_files:
            if self.slicer_mode.get() == "new":
                ready = bool(self.slicer_model_name.get().strip())
            else:
                ready = bool(self.slicer_selected_model.get())
        
        if ready:
            self.slicer_exec_btn.configure(state="normal")
        else:
            self.slicer_exec_btn.configure(state="disabled")
    
    def _execute_slicer(self):
        """スライサー実行"""
        if not self.slicer_files:
            return
        
        # 出力先を決定
        if self.slicer_mode.get() == "new":
            target_name = self.slicer_model_name.get().strip()
        else:
            target_name = self.slicer_selected_model.get()
        
        output_folder = str(PROJECT_DIR / "RVC-beta0717" / "logs" / target_name / "0_gt_wavs")
        
        # パラメータを設定（デフォルト値）
        self.slicer_params = {
            'threshold': -40.0,
            'min_length': 3.0,
            'max_length': 10.0,
            'min_silence': 0.3,
            'mode': self.slicer_mode.get(),
            'model_name': target_name,
            'output_folder': output_folder,
            'input_files': self.slicer_files.copy()
        }
        
        self.is_processing = True
        self.slicer_exec_btn.configure(state="disabled", text="処理中...")
        
        self.slicer_progress.pack(pady=5)
        self.slicer_status.pack()
        self.slicer_progress.set(0)
        self.slicer_status.configure(text="スライス処理中...", text_color=COLORS["text_secondary"])
        
        mode_str = "新規作成" if self.slicer_mode.get() == "new" else "追加"
        self._log(f"\n{'='*30}")
        self._log(f"Start: RVC Dataset Slicer ({mode_str})")
        self._log(f"Model: {target_name}")
        self._log(f"Files: {len(self.slicer_files)} files")
        self._log(f"Output: {output_folder}")
        
        thread = threading.Thread(target=self._run_slicer)
        thread.daemon = True
        thread.start()
        
        self._animate_slicer()
        self._poll()
    
    def _animate_slicer(self):
        """スライサー処理中のアニメーション（改善版）"""
        if self.is_processing:
            v = self.slicer_progress.get()
            if v < 0.9:
                # よりスムーズな進捗表示
                increment = max(0.001, (0.9 - v) * 0.01)
                self.slicer_progress.set(min(0.9, v + increment))
            self.root.after(50, self._animate_slicer)  # 更新間隔を短縮
    
    def _on_slicer_complete(self, result):
        """スライサー処理完了"""
        self.is_processing = False
        self.slicer_progress.set(1.0)
        
        step = WORKFLOW_STEPS[self.current_step_index]
        self.step_status[step["id"]] = "done"
        
        self._log(f"[SUCCESS] Created {result['chunks_created']} files!")
        self.slicer_status.configure(text=f"✓ {result['chunks_created']}個のファイルを作成しました",
                                      text_color=COLORS["success"])
        
        # ボタンを「フォルダを開く & 次へ」に変更
        self.slicer_exec_btn.configure(state="normal", text="📂 開く & 次へ",
                                        fg_color=COLORS["success"],
                                        command=lambda: self._slicer_open_next(result['output_folder']))
    
    def _slicer_open_next(self, folder):
        """スライサー完了後、出力フォルダを開いて次へ"""
        if os.path.exists(folder):
            os.startfile(folder)
        self._next_step()
    
    # ==================== ボーカルチェンジUI ====================
    
    def _create_converter_ui(self):
        """ボーカルチェンジ専用UI（RVC音声変換）"""
        # 既存フレームがあれば削除
        if hasattr(self, 'converter_frame') and self.converter_frame:
            self.converter_frame.destroy()
            self.converter_frame = None
        
        # データをリセット
        self.converter_input_file = None
        self.converter_model = ctk.StringVar(value="")
        self.converter_pitch = ctk.IntVar(value=0)
        
        # 利用可能なモデルを取得
        self.converter_models = self._get_available_models()
        if self.converter_models:
            self.converter_model.set(self.converter_models[0]['name'])
        
        # フレーム作成（初期位置は画面外）
        self.converter_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.converter_frame.place(relx=0.5, rely=1.5, anchor="center")  # 画面外で要素を構築
        
        # === ヘッダー ===
        step = WORKFLOW_STEPS[self.current_step_index]
        ctk.CTkLabel(self.converter_frame, text=f"STEP {step['id']}", font=self._font(12),
                     text_color=COLORS["accent"]).pack()
        ctk.CTkLabel(self.converter_frame, text=step["name"], font=self._font(24, "bold"),
                     text_color=COLORS["text_primary"]).pack(pady=(3, 5))
        ctk.CTkLabel(self.converter_frame, text="学習済みモデルで声質変換", font=self._font(11),
                     text_color=COLORS["text_secondary"]).pack(pady=(0, 15))
        
        # === モデル選択 ===
        model_frame = ctk.CTkFrame(self.converter_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        model_frame.pack(fill="x", pady=5, padx=20)
        
        model_inner = ctk.CTkFrame(model_frame, fg_color="transparent")
        model_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(model_inner, text="🎤 使用モデル:", font=self._font(12),
                     text_color=COLORS["text_primary"]).pack(side="left")
        
        if self.converter_models:
            model_names = [m['name'] for m in self.converter_models]
            ctk.CTkOptionMenu(model_inner, values=model_names,
                               variable=self.converter_model, font=self._font(11),
                               fg_color=COLORS["bg_console"],
                               button_color=COLORS["accent"],
                               button_hover_color=COLORS["accent_glow"],
                               dropdown_fg_color=COLORS["bg_card"],
                               width=200).pack(side="left", padx=15)
        else:
            ctk.CTkLabel(model_inner, text="⚠ モデルが見つかりません",
                         font=self._font(11), text_color="#ef4444").pack(side="left", padx=15)
        
        # === 変換対象ファイル ===
        input_frame = ctk.CTkFrame(self.converter_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        input_frame.pack(fill="x", pady=5, padx=20)
        
        input_header = ctk.CTkFrame(input_frame, fg_color="transparent")
        input_header.pack(fill="x", padx=15, pady=(10, 5))
        
        ctk.CTkLabel(input_header, text="🎵 変換対象ボーカル", font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(side="left")
        
        # ドロップゾーン
        self.converter_drop_zone = ctk.CTkFrame(input_frame, fg_color=COLORS["bg_console"],
                                                  corner_radius=8, height=80,
                                                  border_width=2, border_color=COLORS["border"])
        self.converter_drop_zone.pack(fill="x", padx=15, pady=(5, 15))
        self.converter_drop_zone.pack_propagate(False)
        
        self.converter_drop_label = ctk.CTkLabel(self.converter_drop_zone, 
                                                  text="📁 ファイルをドロップ または クリックして選択",
                                                  font=self._font(11), text_color=COLORS["text_muted"])
        self.converter_drop_label.pack(expand=True)
        
        # クリックでファイル選択
        self.converter_drop_zone.bind("<Button-1>", lambda e: self._converter_select_file())
        self.converter_drop_label.bind("<Button-1>", lambda e: self._converter_select_file())
        
        # ドラッグ＆ドロップ対応
        try:
            self.converter_drop_zone.drop_target_register(DND_FILES)
            self.converter_drop_zone.dnd_bind('<<Drop>>', self._converter_on_drop)
        except:
            pass
        
        # === パラメータ ===
        param_frame = ctk.CTkFrame(self.converter_frame, fg_color=COLORS["bg_card"], corner_radius=10)
        param_frame.pack(fill="x", pady=5, padx=20)
        
        param_header = ctk.CTkFrame(param_frame, fg_color="transparent")
        param_header.pack(fill="x", padx=15, pady=(12, 5))
        
        ctk.CTkLabel(param_header, text="⚙ ピッチシフト", font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(side="left")
        
        # 説明文
        desc_text = "元の声と変換先の声の高さが違う場合に調整します\n" \
                    "例: 男性→女性モデル: +12  /  女性→男性モデル: -12"
        ctk.CTkLabel(param_frame, text=desc_text, font=self._font(10),
                     text_color=COLORS["text_muted"], justify="left").pack(padx=15, anchor="w")
        
        param_inner = ctk.CTkFrame(param_frame, fg_color="transparent")
        param_inner.pack(fill="x", padx=15, pady=(8, 12))
        
        # スライダー値表示
        self.converter_pitch_label = ctk.CTkLabel(param_inner, text="+0 半音", font=self._font(12, "bold"),
                                                   text_color=COLORS["accent"], width=80)
        self.converter_pitch_label.pack(side="right")
        
        pitch_slider = ctk.CTkSlider(param_inner, from_=-12, to=12, number_of_steps=24,
                                      variable=self.converter_pitch,
                                      fg_color=COLORS["bg_console"],
                                      progress_color=COLORS["accent"],
                                      button_color=COLORS["accent_light"],
                                      width=200,
                                      command=lambda v: self.converter_pitch_label.configure(
                                          text=f"{int(v):+d} 半音"))
        pitch_slider.pack(side="right", padx=10)
        
        ctk.CTkLabel(param_inner, text="低く ←", font=self._font(9),
                     text_color=COLORS["text_muted"]).pack(side="left")
        ctk.CTkLabel(param_inner, text="→ 高く", font=self._font(9),
                     text_color=COLORS["text_muted"]).pack(side="right", padx=(0, 10))
        
        # === 実行ボタン ===
        exec_frame = ctk.CTkFrame(self.converter_frame, fg_color="transparent")
        exec_frame.pack(pady=15)
        
        self.converter_exec_btn = ctk.CTkButton(exec_frame, text="変換実行", font=self._font(13, "bold"),
                                                 fg_color=COLORS["accent"], hover_color=COLORS["accent_glow"],
                                                 height=40, width=160, corner_radius=20, state="disabled",
                                                 command=self._execute_converter)
        self.converter_exec_btn.pack(side="left", padx=5)
        
        # プログレスバーとステータス（後で表示）
        self.converter_progress = ctk.CTkProgressBar(self.converter_frame, progress_color=COLORS["accent"],
                                                      fg_color=COLORS["bg_card"], width=350, height=5)
        self.converter_progress.set(0)
        self.converter_status = ctk.CTkLabel(self.converter_frame, text="", font=self._font(11),
                                              text_color=COLORS["text_secondary"])
    
    def _get_available_models(self):
        """利用可能なRVCモデル一覧を取得"""
        models = []
        
        # weightsフォルダ
        weights_dir = PROJECT_DIR / "RVC-beta0717" / "weights"
        if weights_dir.exists():
            for f in weights_dir.iterdir():
                if f.suffix == ".pth" and f.name != ".gitignore":
                    # 対応するインデックスファイルを探す
                    model_name = f.stem
                    index_path = None
                    logs_dir = PROJECT_DIR / "RVC-beta0717" / "logs" / model_name
                    if logs_dir.exists():
                        index_files = list(logs_dir.glob("added_*.index"))
                        if index_files:
                            index_path = str(index_files[0])
                    
                    models.append({
                        'name': model_name,
                        'model_path': str(f),
                        'index_path': index_path
                    })
        
        return models
    
    def _converter_select_file(self):
        """ファイル選択ダイアログ"""
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="変換対象ボーカルを選択",
            filetypes=[("Audio", "*.wav *.mp3 *.flac *.m4a *.ogg"), ("All", "*.*")])
        if path:
            self._converter_set_file(path)
    
    def _converter_on_drop(self, event):
        """ドロップイベント"""
        path = event.data.strip('{}')
        self._converter_set_file(path)
    
    def _converter_set_file(self, path):
        """ファイルを設定"""
        if os.path.isfile(path):
            self.converter_input_file = path
            filename = os.path.basename(path)
            if len(filename) > 40:
                filename = filename[:37] + "..."
            self.converter_drop_label.configure(text=f"✓ {filename}",
                                                 text_color=COLORS["success"])
            self.converter_drop_zone.configure(border_color=COLORS["success"])
            self._check_converter_ready()
    
    def _check_converter_ready(self):
        """実行可能かチェック"""
        ready = bool(self.converter_input_file) and bool(self.converter_model.get())
        self.converter_exec_btn.configure(state="normal" if ready else "disabled")
    
    def _execute_converter(self):
        """ボーカルチェンジ実行"""
        if not self.converter_input_file or not self.converter_model.get():
            return
        
        # モデル情報を取得
        selected_name = self.converter_model.get()
        model_info = next((m for m in self.converter_models if m['name'] == selected_name), None)
        if not model_info:
            self._log("[ERROR] Model not found")
            return
        
        self.is_processing = True
        self.converter_exec_btn.configure(state="disabled", text="変換中...")
        
        self.converter_progress.pack(pady=5)
        self.converter_status.pack()
        self.converter_progress.set(0)
        self.converter_status.configure(text="RVC推論中...", text_color=COLORS["text_secondary"])
        
        self._log(f"\n{'='*30}")
        self._log(f"Start: Voice Conversion")
        self._log(f"Model: {selected_name}")
        self._log(f"Input: {os.path.basename(self.converter_input_file)}")
        self._log(f"Pitch: {self.converter_pitch.get():+d} semitones")
        
        # バックグラウンドで実行
        thread = threading.Thread(target=self._run_converter, args=(model_info,))
        thread.daemon = True
        thread.start()
        
        self._animate_converter()
        self._poll()
    
    def _animate_converter(self):
        """変換処理中のアニメーション"""
        if self.is_processing:
            v = self.converter_progress.get()
            if v < 0.9:
                self.converter_progress.set(v + 0.003)
            self.root.after(100, self._animate_converter)
    
    def _run_converter(self, model_info):
        """RVC変換を実行"""
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            sys.path.insert(0, str(PROJECT_DIR / "RVC-beta0717"))
            
            from voice_converter import VoiceConverter
            
            self.output_queue.put("[INFO] Loading model...")
            
            converter = VoiceConverter(
                model_path=model_info['model_path'],
                index_path=model_info.get('index_path', "")
            )
            
            # 出力パスを生成
            output_dir = PROJECT_DIR / "output" / "converted"
            os.makedirs(output_dir, exist_ok=True)
            
            input_name = os.path.splitext(os.path.basename(self.converter_input_file))[0]
            output_path = str(output_dir / f"{input_name}_{model_info['name']}.wav")
            
            self.output_queue.put("[INFO] Converting...")
            
            result = converter.convert(
                input_path=self.converter_input_file,
                output_path=output_path,
                pitch_shift=self.converter_pitch.get()
            )
            
            if result['success']:
                self.output_queue.put(f"[SUCCESS] Output: {os.path.basename(output_path)}")
                self.root.after(0, lambda: self._on_converter_complete(result))
            else:
                self.output_queue.put(f"[ERROR] Conversion failed")
                self.root.after(0, lambda: self._on_error("Conversion failed"))
                
        except Exception as e:
            self.output_queue.put(f"[ERROR] {e}")
            import traceback
            traceback.print_exc()
            self.root.after(0, lambda: self._on_error(str(e)))
    
    def _on_converter_complete(self, result):
        """変換処理完了"""
        self.is_processing = False
        self.converter_progress.set(1.0)
        
        step = WORKFLOW_STEPS[self.current_step_index]
        self.step_status[step["id"]] = "done"
        
        self._log(f"[SUCCESS] Conversion complete!")
        self.converter_status.configure(text="✓ 変換完了！",
                                         text_color=COLORS["success"])
        
        # ボタンを更新
        output_folder = os.path.dirname(result['output'])
        self.converter_exec_btn.configure(state="normal", text="📂 開く & 次へ",
                                           fg_color=COLORS["success"],
                                           command=lambda: self._converter_open_next(output_folder))
    
    def _converter_open_next(self, folder):
        """変換完了後、出力フォルダを開いて次へ"""
        if os.path.exists(folder):
            os.startfile(folder)
        self._next_step()


    def _create_console(self):
        console = ctk.CTkFrame(self.root, fg_color=COLORS["bg_sidebar"], corner_radius=0)
        console.grid(row=1, column=2, sticky="nsew")
        
        header = ctk.CTkFrame(console, fg_color="transparent", height=40)
        header.pack(fill="x", padx=10, pady=(10, 5))
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="Console", font=self._font(12, "bold"),
                     text_color=COLORS["text_primary"]).pack(side="left")
        ctk.CTkButton(header, text="Clear", font=self._font(9), width=45, height=22,
                      fg_color=COLORS["bg_card"], hover_color=COLORS["bg_hover"],
                      command=self._clear_console).pack(side="right")
        
        self.console = ctk.CTkTextbox(console, fg_color=COLORS["bg_console"],
                                       text_color=COLORS["text_console"],
                                       font=("Consolas", 10), corner_radius=6, wrap="word", state="disabled")
        self.console.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self._log("Vocal Change v2.3")
        self._log("RVC Slicer: Enabled")
        self._check_gpu()
    
    def _check_gpu(self):
        try:
            import torch
            if torch.cuda.is_available():
                self._log(f"[OK] GPU: {torch.cuda.get_device_name(0)}")
            else:
                self._log("[WARN] CUDA not available")
        except:
            pass
    
    def _log(self, text):
        self.console.configure(state="normal")
        self.console.insert("end", text + "\n")
        self.console.see("end")
        self.console.configure(state="disabled")
    
    def _clear_console(self):
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")
    
    def _fade_in_frame(self, frame, duration=250, target_rely=0.5):
        """フレームをフェードインアニメーションで表示（下から上にスライド）"""
        if frame is None:
            return
        
        # レイアウト計算を完了させる
        self.root.update_idletasks()
        
        # 開始位置（少し下から）と終了位置
        start_rely = target_rely + 0.08
        end_rely = target_rely
        
        steps = 15
        interval = duration // steps
        
        def animate(step):
            if step >= steps:
                # 最終位置に固定
                try:
                    frame.place_configure(rely=end_rely)
                except:
                    pass
                return
            
            if frame is None:
                return
            
            # 位置をスムーズに中央へ
            progress = (step + 1) / steps
            # イージング関数（ease-out cubic）
            eased = 1 - (1 - progress) ** 3
            
            new_rely = start_rely - ((start_rely - end_rely) * eased)
            try:
                frame.place_configure(rely=new_rely)
            except:
                return
            
            self.root.after(interval, lambda: animate(step + 1))
        
        # アニメーション開始
        animate(0)
    
    def _update_display(self):
        step = WORKFLOW_STEPS[self.current_step_index]
        
        # ステップタイプを判定
        is_slicer_step = step["id"] == "2"
        is_converter_step = step["id"] == "3"  # ボーカルチェンジ
        is_mixer_step = step["id"] == "4"  # 最終ミックス
        
        # 各専用UIを非表示（該当ステップ以外）
        if not is_slicer_step and self.slicer_frame:
            self.slicer_frame.destroy()
            self.slicer_frame = None
        
        if not is_converter_step and hasattr(self, 'converter_frame') and self.converter_frame:
            self.converter_frame.destroy()
            self.converter_frame = None
        
        if not is_mixer_step and self.mixer_frame:
            self.mixer_frame.destroy()
            self.mixer_frame = None
        
        if is_slicer_step:
            # スライサーUI
            self.center_frame.place_forget()
            self._create_slicer_ui()
            self._fade_in_frame(self.slicer_frame)
        elif is_converter_step:
            # ボーカルチェンジUI
            self.center_frame.place_forget()
            self._create_converter_ui()
            self._fade_in_frame(self.converter_frame)
        elif is_mixer_step:
            # 最終ミックスUI
            self.center_frame.place_forget()
            self._create_mixer_ui(step["id"])
            self._fade_in_frame(self.mixer_frame)
        else:
            # 通常UIを表示（フェードイン付き）
            self.center_frame.place(relx=0.5, rely=0.45, anchor="center")
            self._fade_in_frame(self.center_frame)
            
            # 通常UIの更新
            self.step_num.configure(text=f"STEP {step['id']}")
            self.title.configure(text=step["name"])
            self.desc_label.configure(text=step["desc"])
            self.drop_hint.configure(text=step["input_hint"])
            
            self.dropped_path = None
            self._stop_marquee()  # マーキーを停止
            self.marquee_canvas.pack_forget()  # Canvasを非表示
            self.drop_text.pack()  # ラベルを表示
            self.drop_icon.configure(text="[+]")
            self.drop_text.configure(text="ファイルをドロップ", text_color=COLORS["text_secondary"])
            self.drop_frame.configure(border_color=COLORS["border"])
            
            for w in self.btn_frame.winfo_children():
                w.pack_forget()
            
            self.exec_btn.configure(state="disabled", text="Execute", fg_color=COLORS["accent"],
                                     command=self._execute)
            
            self.progress.pack_forget()
            self.status.pack_forget()
            self.progress.set(0)
        
        # サイドバーのステップ表示を更新（共通）
        for i, s in enumerate(WORKFLOW_STEPS):
            w = self.step_widgets[s["id"]]
            status = self.step_status[s["id"]]
            
            if status == "done":
                w["row"].configure(fg_color="transparent")
                w["num"].configure(text="[OK]", text_color=COLORS["step_done"])
                w["name"].configure(text_color=COLORS["text_primary"])
            elif i == self.current_step_index:
                w["row"].configure(fg_color=COLORS["accent"])
                w["num"].configure(text=s["id"], text_color=COLORS["text_primary"])
                w["name"].configure(text_color=COLORS["text_primary"])
            else:
                w["row"].configure(fg_color="transparent")
                w["num"].configure(text=s["id"], text_color=COLORS["step_pending"])
                w["name"].configure(text_color=COLORS["text_muted"])
    
    def _goto_step(self, index):
        if not self.is_processing:
            self.current_step_index = index
            self._update_display()
            self._log(f">> STEP {WORKFLOW_STEPS[index]['id']}: {WORKFLOW_STEPS[index]['name']}")
    
    def _skip(self):
        step = WORKFLOW_STEPS[self.current_step_index]
        if step["optional"]:
            self._log(f"Skipped: {step['name']}")
            self._next_step()
    
    def _next_step(self):
        if self.current_step_index < len(WORKFLOW_STEPS) - 1:
            self.current_step_index += 1
            self._update_display()
        else:
            self._log("All steps completed!")
    
    def _reset(self):
        self.current_step_index = 0
        self.step_status = {s["id"]: "pending" for s in WORKFLOW_STEPS}
        self._update_display()
        self._clear_console()
        self._log("Workflow reset")
        self._check_gpu()
    
    def _browse(self):
        from tkinter import filedialog
        step = WORKFLOW_STEPS[self.current_step_index]
        
        if step["input_type"] == "file":
            path = filedialog.askopenfilename(
                title="音声ファイルを選択",
                filetypes=[("Audio", "*.wav *.mp3 *.flac *.m4a *.ogg *.wma"), ("All", "*.*")])
        else:
            # フォルダ選択: ファイルを選択させて親フォルダを取得（ファイルが見える）
            path = filedialog.askopenfilename(
                title="フォルダ内の音声ファイルを選択（そのフォルダが使用されます）",
                filetypes=[("Audio", "*.wav *.mp3 *.flac *.m4a *.ogg *.wma"), ("All", "*.*")])
            if path:
                path = os.path.dirname(path)  # 親フォルダを取得
        
        if path:
            self._handle_drop(path)
    
    def _on_drop(self, event):
        self._handle_drop(event.data.strip('{}'))
    
    def _handle_drop(self, path):
        step = WORKFLOW_STEPS[self.current_step_index]
        name = os.path.basename(path)
        
        # 入力検証
        if step["input_type"] == "file":
            is_valid, error_msg = validate_audio_file(path, check_content=False)
            if not is_valid:
                self._log(f"[ERROR] Invalid file: {error_msg}")
                self.drop_icon.configure(text="[!]")
                self.drop_frame.configure(border_color="#ef4444")
                self.drop_text.configure(text=f"Invalid: {error_msg[:30]}", text_color="#ef4444")
                return
        elif step["input_type"] == "folder":
            is_valid, error_msg = validate_folder(path, must_contain_audio=True)
            if not is_valid:
                self._log(f"[ERROR] Invalid folder: {error_msg}")
                self.drop_icon.configure(text="[!]")
                self.drop_frame.configure(border_color="#ef4444")
                self.drop_text.configure(text=f"Invalid: {error_msg[:30]}", text_color="#ef4444")
                return
        
        self.dropped_path = path
        
        self.drop_icon.configure(text="[OK]")
        self.drop_frame.configure(border_color=COLORS["accent"])
        
        # 長いファイル名はマーキーアニメーション
        max_chars = 30
        if len(name) > max_chars:
            self._start_marquee(name)
        else:
            self._stop_marquee()
            self.drop_text.pack()
            self.marquee_canvas.pack_forget()
            self.drop_text.configure(text=name, text_color=COLORS["accent_light"])
        
        self.exec_btn.configure(state="normal")
        self.exec_btn.pack(side="left", padx=3)
        
        if step["optional"]:
            self.skip_btn.pack(side="left", padx=3)
        
        self._log(f"Selected: {name}")
    
    def _start_marquee(self, text):
        """Canvas ベースのスムーズマーキーを開始"""
        self.marquee_full_text = text
        self.marquee_running = True
        
        # ラベルを隠してCanvasを表示
        self.drop_text.pack_forget()
        self.marquee_canvas.pack()
        
        # Canvas 設定
        canvas = self.marquee_canvas
        canvas.delete("all")
        
        # フォント設定
        font_family = FONT_FAMILY
        font_size = 12
        
        # テキストを作成（右端から開始）
        canvas_width = 320
        self.marquee_text_id = canvas.create_text(
            canvas_width, 11,  # 右端、中央揃え
            text=text, 
            font=(font_family, font_size),
            fill=COLORS["accent_light"],
            anchor="w"
        )
        
        # テキストの幅を取得
        bbox = canvas.bbox(self.marquee_text_id)
        if bbox:
            self.marquee_text_width = bbox[2] - bbox[0]
        else:
            self.marquee_text_width = len(text) * 10
        
        # 初期位置（最初は表示領域内に配置）
        canvas.coords(self.marquee_text_id, 0, 11)
        
        # 待機フレーム（最初は少し表示してから動き出す）
        self.marquee_wait_frames = 90  # 約1.5秒
        self.marquee_x = 0.0
        
        self._update_marquee_canvas()
    
    def _stop_marquee(self):
        """マーキーを停止"""
        self.marquee_running = False
        self.marquee_canvas.delete("all")
    
    def _update_marquee_canvas(self):
        """Canvasマーキーを更新（60fps ピクセル単位スクロール）"""
        if not self.marquee_running:
            return
        
        canvas = self.marquee_canvas
        canvas_width = 320
        
        # 待機中
        if self.marquee_wait_frames > 0:
            self.marquee_wait_frames -= 1
            self.root.after(16, self._update_marquee_canvas)
            return
        
        # ピクセル単位で移動（負の方向 = 左へ）
        self.marquee_x -= 1.0  # 1ピクセル/フレーム
        
        # テキストが完全に左に消えたら右から再登場
        if self.marquee_x < -self.marquee_text_width - 20:
            self.marquee_x = canvas_width
            self.marquee_wait_frames = 30  # 少し待機
        
        # 位置を更新
        canvas.coords(self.marquee_text_id, self.marquee_x, 11)
        
        # 60fps
        self.root.after(16, self._update_marquee_canvas)
    
    def _execute(self):
        if not self.dropped_path:
            return
        
        step = WORKFLOW_STEPS[self.current_step_index]
        
        # データスライスは専用ダイアログを開く
        if step.get("custom_dialog") == "slicer":
            self._open_slicer_dialog()
            return
        
        self._run_processing()
    
    def _open_slicer_dialog(self):
        """スライサー設定ダイアログを開く"""
        dialog = SlicerDialog(self.root, self.dropped_path, self._on_slicer_execute)
    
    def _on_slicer_execute(self, params):
        """スライサーダイアログから実行が呼ばれた"""
        self.slicer_params = params
        self._run_slicer_processing()
    
    def _run_processing(self):
        """通常の処理を実行"""
        step = WORKFLOW_STEPS[self.current_step_index]
        self.is_processing = True
        self.exec_btn.configure(state="disabled", text="...")
        self.skip_btn.pack_forget()
        
        self.progress.pack(pady=5)
        self.status.pack()
        self.progress.set(0)
        self.status.configure(text="Running...", text_color=COLORS["text_secondary"])
        
        self._log(f"\n{'='*30}")
        self._log(f"Start: {step['name']}")
        
        thread = threading.Thread(target=self._run_tool)
        thread.daemon = True
        thread.start()
        
        self._animate()
        self._poll()
    
    def _run_slicer_processing(self):
        """スライサー処理を実行"""
        step = WORKFLOW_STEPS[self.current_step_index]
        self.is_processing = True
        self.exec_btn.configure(state="disabled", text="...")
        self.skip_btn.pack_forget()
        
        self.progress.pack(pady=5)
        self.status.pack()
        self.progress.set(0)
        self.status.configure(text="Slicing...", text_color=COLORS["text_secondary"])
        
        mode_str = "新規作成" if self.slicer_params.get('mode') == 'new' else "追加"
        self._log(f"\n{'='*30}")
        self._log(f"Start: RVC Dataset Slicer ({mode_str})")
        self._log(f"Model: {self.slicer_params.get('model_name', 'N/A')}")
        self._log(f"Files: {len(self.slicer_params.get('input_files', []))} files")
        self._log(f"Threshold: {self.slicer_params['threshold']:.0f} dB")
        self._log(f"Length: {self.slicer_params['min_length']:.1f}s - {self.slicer_params['max_length']:.1f}s")
        
        thread = threading.Thread(target=self._run_slicer)
        thread.daemon = True
        thread.start()
        
        self._animate()
        self._poll()
    
    def _run_slicer(self):
        """スライサーを直接実行（複数ファイル対応）"""
        try:
            sys.path.insert(0, str(TOOLS_DIR))
            from rvc_slicer import AudioSlicer
            
            slicer = AudioSlicer(
                threshold=self.slicer_params['threshold'],
                min_length=self.slicer_params['min_length'],
                max_length=self.slicer_params['max_length'],
                min_silence=self.slicer_params['min_silence']
            )
            
            # 出力フォルダを取得・作成
            output_folder = self.slicer_params.get('output_folder')
            input_files = self.slicer_params.get('input_files', [])
            
            if not output_folder or not input_files:
                # 旧互換：フォルダベースの処理
                self.output_queue.put("[INFO] Processing folder...")
                result = slicer.process_folder(self.dropped_path)
            else:
                # 新方式：複数ファイルを指定フォルダに出力
                self.output_queue.put(f"[INFO] Processing {len(input_files)} files...")
                
                # 出力フォルダを作成
                os.makedirs(output_folder, exist_ok=True)
                
                total_chunks = 0
                files_processed = 0
                
                for i, filepath in enumerate(input_files):
                    filename = os.path.basename(filepath)
                    self.output_queue.put(f"[{i+1}/{len(input_files)}] {filename[:40]}...")
                    
                    try:
                        # ファイルを処理してチャンクを作成
                        chunks = slicer.slice_file(filepath)
                        
                        # チャンクを出力フォルダに保存
                        base_name = os.path.splitext(filename)[0]
                        for j, chunk in enumerate(chunks):
                            out_path = os.path.join(output_folder, f"{base_name}_{j:03d}.wav")
                            slicer.save_chunk(chunk, out_path)
                        
                        total_chunks += len(chunks)
                        files_processed += 1
                    except Exception as e:
                        self.output_queue.put(f"[WARN] {filename}: {e}")
                
                result = {
                    'success': True,
                    'files_processed': files_processed,
                    'chunks_created': total_chunks,
                    'output_folder': output_folder
                }
            
            if result['success']:
                self.output_queue.put(f"[INFO] Files processed: {result['files_processed']}")
                self.output_queue.put(f"[INFO] Chunks created: {result['chunks_created']}")
                self.output_queue.put(f"[INFO] Output: {result['output_folder']}")
                self.root.after(0, lambda: self._on_slicer_done(result))
            else:
                self.output_queue.put(f"[ERROR] {result.get('error', 'Unknown error')}")
                self.root.after(0, lambda: self._on_error("Processing failed"))
                
        except Exception as e:
            self.output_queue.put(f"[ERROR] {e}")
            self.root.after(0, lambda: self._on_error(str(e)))
    
    def _on_slicer_done(self, result):
        """スライサー処理完了"""
        self.is_processing = False
        step = WORKFLOW_STEPS[self.current_step_index]
        self.step_status[step["id"]] = "done"
        self._log(f"[SUCCESS] Created {result['chunks_created']} files!")
        
        # インラインスライサーUIの場合
        if self.slicer_frame:
            self._on_slicer_complete(result)
        else:
            # 従来のUI
            self.progress.set(1.0)
            self.status.configure(text=f"Created {result['chunks_created']} files!", text_color=COLORS["success"])
            self.exec_btn.configure(state="normal", text="Open & Next", fg_color=COLORS["success"],
                                     command=lambda: self._open_folder_next(result['output_folder']))
    
    def _open_folder_next(self, folder):
        if os.path.exists(folder):
            os.startfile(folder)
        self._next_step()

    
    def _animate(self):
        """プログレスバーのアニメーション（改善版）"""
        if self.is_processing:
            v = self.progress.get()
            # よりスムーズな進捗表示（0.9まで段階的に増加）
            if v < 0.9:
                # 処理が進むにつれて増加量を減らす
                increment = max(0.001, (0.9 - v) * 0.01)
                self.progress.set(min(0.9, v + increment))
            self.root.after(50, self._animate)  # 更新間隔を短縮（80ms -> 50ms）
    
    def _poll(self):
        try:
            while True:
                line = self.output_queue.get_nowait()
                self._log(line)
        except queue.Empty:
            pass
        
        if self.is_processing:
            self.root.after(50, self._poll)
    
    def _run_tool(self):
        try:
            step = WORKFLOW_STEPS[self.current_step_index]
            script = TOOLS_DIR / step["script"]
            script_name = step["script"]
            
            # EXE化時は直接インポートして実行
            if getattr(sys, 'frozen', False):
                try:
                    from tool_runner import run_tool_direct
                except ImportError:
                    # tool_runnerが見つからない場合のフォールバック
                    self.output_queue.put("[ERROR] tool_runner module not found")
                    self.root.after(0, lambda: self._on_error("tool_runner module not found"))
                    return
                
                def run_in_thread():
                    try:
                        return_code = run_tool_direct(
                            script_name,
                            [self.dropped_path],
                            self.output_queue,
                            TOOLS_DIR
                        )
                        self.root.after(0, lambda: self._on_done(return_code))
                    except Exception as e:
                        self.output_queue.put(f"[ERROR] {e}")
                        import traceback
                        self.output_queue.put(traceback.format_exc())
                        self.root.after(0, lambda: self._on_error(str(e)))
                
                thread = threading.Thread(target=run_in_thread)
                thread.daemon = True
                thread.start()
            else:
                # 通常実行時はsubprocessを使用
                try:
                    from tool_runner import run_tool_subprocess
                    self.process = run_tool_subprocess(
                        script,
                        [self.dropped_path],
                        self.output_queue
                    )
                    
                    def read_output():
                        for line in iter(self.process.stdout.readline, ''):
                            if line:
                                self.output_queue.put(line.rstrip())
                        self.process.wait()
                        self.root.after(0, lambda: self._on_done(self.process.returncode))
                    
                    thread = threading.Thread(target=read_output)
                    thread.daemon = True
                    thread.start()
                except ImportError:
                    # フォールバック：直接subprocessを使用
                    env = os.environ.copy()
                    env["PYTHONUNBUFFERED"] = "1"
                    env["VOCAL_CHANGE_GUI"] = "1"
                    
                    self.process = subprocess.Popen(
                        [sys.executable, "-u", str(script), self.dropped_path],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        cwd=str(script.parent),
                        encoding="utf-8",
                        errors="replace",
                        env=env,
                        bufsize=1
                    )
                    
                    def read_output():
                        for line in iter(self.process.stdout.readline, ''):
                            if line:
                                self.output_queue.put(line.rstrip())
                        self.process.wait()
                        self.root.after(0, lambda: self._on_done(self.process.returncode))
                    
                    thread = threading.Thread(target=read_output)
                    thread.daemon = True
                    thread.start()
            
        except Exception as e:
            self.output_queue.put(f"[ERROR] {e}")
            import traceback
            self.output_queue.put(traceback.format_exc())
            self.root.after(0, lambda: self._on_error(str(e)))
    
    def _on_done(self, code):
        self.is_processing = False
        self.progress.set(1.0)
        step = WORKFLOW_STEPS[self.current_step_index]
        
        if code == 0:
            self.step_status[step["id"]] = "done"
            self._log(f"[SUCCESS] Done!")
            
            self.status.configure(text="Complete!", text_color=COLORS["success"])
            self.exec_btn.configure(state="normal", text="Open & Next", fg_color=COLORS["success"],
                                     command=self._open_next)
        else:
            self._log(f"[ERROR] Failed (code: {code})")
            self.status.configure(text=f"Error", text_color="#ef4444")
            self.exec_btn.configure(state="normal", text="Retry", fg_color="#ef4444",
                                     command=self._retry)
    
    def _open_next(self):
        step = WORKFLOW_STEPS[self.current_step_index]
        out = step.get("output_dir", "")
        
        if out == "input_folder":
            folder = self.dropped_path
        elif out == "input_parent/cleaned_output":
            folder = os.path.join(os.path.dirname(self.dropped_path), "cleaned_output")
        else:
            folder = str(OUTPUT_DIR / out)
        
        if os.path.exists(folder):
            os.startfile(folder)
        
        self._next_step()
    
    def _retry(self):
        path = self.dropped_path
        self._update_display()
        if path:
            self._handle_drop(path)
    
    def _on_error(self, msg):
        self.is_processing = False
        self.status.configure(text="Error", text_color="#ef4444")
        self.exec_btn.configure(state="normal", text="Retry", fg_color="#ef4444",
                                 command=self._retry)
    
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    # エラーログファイルの設定（EXE化時もエラーを記録）
    error_log_path = None
    try:
        if getattr(sys, 'frozen', False):
            error_log_path = Path(sys.executable).parent / "vocal_change_error.log"
        else:
            error_log_path = Path(__file__).parent.parent.parent / "vocal_change_error.log"
    except:
        error_log_path = Path("vocal_change_error.log")
    
    def _write_error_log(msg):
        try:
            with open(error_log_path, "a", encoding="utf-8") as f:
                import datetime
                f.write(f"[{datetime.datetime.now()}] {msg}\n")
        except: pass
    
    # #region agent log
    _debug_log("vocal_change_gui.py:2589", "Main entry point", {"__name__": __name__, "frozen": getattr(sys, 'frozen', False), "LOG_PATH": str(LOG_PATH)}, "E")
    _write_error_log(f"Main entry point - frozen: {getattr(sys, 'frozen', False)}, LOG_PATH: {LOG_PATH}")
    # #endregion
    
    try:
        # #region agent log
        _debug_log("vocal_change_gui.py:2592", "Before VocalChangeApp()", {}, "E")
        _write_error_log("Before VocalChangeApp()")
        # #endregion
        app = VocalChangeApp()
        # #region agent log
        _debug_log("vocal_change_gui.py:2595", "VocalChangeApp() created successfully", {}, "E")
        _write_error_log("VocalChangeApp() created successfully")
        # #endregion
    except Exception as e:
        # #region agent log
        import traceback as _tb
        tb_str = _tb.format_exc()
        _debug_log("vocal_change_gui.py:2598", "VocalChangeApp() creation failed", {"error": str(e), "traceback": tb_str}, "E")
        _write_error_log(f"VocalChangeApp() creation failed: {e}\n{tb_str}")
        # #endregion
        import traceback
        traceback.print_exc()
        # EXE化時はエラーログファイルに出力
        if getattr(sys, 'frozen', False):
            _write_error_log(f"FATAL ERROR: {e}\n{tb_str}")
        raise
    
    try:
        # #region agent log
        _debug_log("vocal_change_gui.py:2605", "Before app.run()", {}, "E")
        _write_error_log("Before app.run()")
        # #endregion
        app.run()
        # #region agent log
        _debug_log("vocal_change_gui.py:2608", "app.run() completed", {}, "E")
        _write_error_log("app.run() completed")
        # #endregion
    except Exception as e:
        # #region agent log
        import traceback as _tb
        tb_str = _tb.format_exc()
        _debug_log("vocal_change_gui.py:2611", "app.run() failed", {"error": str(e), "traceback": tb_str}, "E")
        _write_error_log(f"app.run() failed: {e}\n{tb_str}")
        # #endregion
        import traceback
        traceback.print_exc()
        # EXE化時はエラーログファイルに出力
        if getattr(sys, 'frozen', False):
            _write_error_log(f"FATAL ERROR: {e}\n{tb_str}")
        raise
