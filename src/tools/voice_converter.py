"""
Voice Converter - RVC音声変換ツール
学習済みRVCモデルを使用してボーカルの声質を変換
"""
import os
import sys
import torch
import numpy as np
from pathlib import Path
from scipy.io import wavfile

# パス設定
SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent.parent
RVC_DIR = PROJECT_DIR / "RVC-beta0717"
OUTPUT_DIR = PROJECT_DIR / "output" / "converted"

# RVCのパスを追加
sys.path.insert(0, str(RVC_DIR))


class VoiceConverter:
    """RVC音声変換クラス"""
    
    def __init__(self, model_path: str, index_path: str = None, device: str = None):
        """
        Args:
            model_path: 学習済みモデル（.pth）のパス
            index_path: インデックスファイル（.index）のパス（オプション）
            device: 使用デバイス（cuda:0, cpu等）
        """
        self.model_path = model_path
        self.index_path = index_path or ""
        
        # デバイス設定
        if device is None:
            self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        self.is_half = torch.cuda.is_available()
        
        # モデル関連
        self.net_g = None
        self.vc = None
        self.cpt = None
        self.tgt_sr = None
        self.hubert_model = None
        self.version = "v2"
        
        # 設定
        self.config = self._create_config()
        
        print(f"[VoiceConverter] Device: {self.device}")
        print(f"[VoiceConverter] Half precision: {self.is_half}")
    
    def _create_config(self):
        """設定オブジェクトを作成"""
        class Config:
            def __init__(self, device, is_half):
                self.device = device
                self.is_half = is_half
                if is_half:
                    self.x_pad = 3
                    self.x_query = 10
                    self.x_center = 60
                    self.x_max = 65
                else:
                    self.x_pad = 1
                    self.x_query = 6
                    self.x_center = 38
                    self.x_max = 41
        
        return Config(self.device, self.is_half)
    
    def load_model(self):
        """モデルをロード"""
        from vc_infer_pipeline import VC
        from lib.infer_pack.models import (
            SynthesizerTrnMs256NSFsid,
            SynthesizerTrnMs256NSFsid_nono,
            SynthesizerTrnMs768NSFsid,
            SynthesizerTrnMs768NSFsid_nono,
        )
        
        print(f"[VoiceConverter] Loading model: {self.model_path}")
        
        self.cpt = torch.load(self.model_path, map_location="cpu")
        self.tgt_sr = self.cpt["config"][-1]
        self.cpt["config"][-3] = self.cpt["weight"]["emb_g.weight"].shape[0]
        
        if_f0 = self.cpt.get("f0", 1)
        self.version = self.cpt.get("version", "v1")
        
        if self.version == "v1":
            if if_f0 == 1:
                self.net_g = SynthesizerTrnMs256NSFsid(*self.cpt["config"], is_half=self.is_half)
            else:
                self.net_g = SynthesizerTrnMs256NSFsid_nono(*self.cpt["config"])
        elif self.version == "v2":
            if if_f0 == 1:
                self.net_g = SynthesizerTrnMs768NSFsid(*self.cpt["config"], is_half=self.is_half)
            else:
                self.net_g = SynthesizerTrnMs768NSFsid_nono(*self.cpt["config"])
        
        del self.net_g.enc_q
        self.net_g.load_state_dict(self.cpt["weight"], strict=False)
        self.net_g.eval().to(self.device)
        
        if self.is_half:
            self.net_g = self.net_g.half()
        else:
            self.net_g = self.net_g.float()
        
        self.vc = VC(self.tgt_sr, self.config)
        
        print(f"[VoiceConverter] Model loaded. Version: {self.version}, SR: {self.tgt_sr}")
    
    def _load_hubert(self):
        """Hubertモデルをロード"""
        from fairseq import checkpoint_utils
        
        hubert_path = str(RVC_DIR / "hubert_base.pt")
        models, _, _ = checkpoint_utils.load_model_ensemble_and_task(
            [hubert_path],
            suffix="",
        )
        self.hubert_model = models[0]
        self.hubert_model = self.hubert_model.to(self.device)
        
        if self.is_half:
            self.hubert_model = self.hubert_model.half()
        else:
            self.hubert_model = self.hubert_model.float()
        
        self.hubert_model.eval()
        print("[VoiceConverter] Hubert model loaded")
    
    def convert(self, input_path: str, output_path: str = None,
                pitch_shift: int = 0, f0_method: str = "rmvpe",
                index_rate: float = 0.66, filter_radius: int = 3,
                resample_sr: int = 0, rms_mix_rate: float = 1.0,
                protect: float = 0.33) -> dict:
        """
        音声を変換
        
        Args:
            input_path: 入力音声ファイルパス
            output_path: 出力パス（Noneの場合は自動生成）
            pitch_shift: ピッチシフト（半音単位）
            f0_method: F0抽出方式（rmvpe, harvest, pm等）
            index_rate: インデックス使用率（0-1）
            filter_radius: フィルター半径
            resample_sr: リサンプリングSR（0=無効）
            rms_mix_rate: RMSミックス率
            protect: 保護率
        
        Returns:
            dict: 処理結果
        """
        from my_utils import load_audio
        
        if self.net_g is None:
            self.load_model()
        
        if self.hubert_model is None:
            self._load_hubert()
        
        # 音声を読み込み
        audio = load_audio(input_path, 16000)
        
        if_f0 = self.cpt.get("f0", 1)
        
        # 変換実行
        audio_opt = self.vc.pipeline(
            self.hubert_model,
            self.net_g,
            0,  # sid
            audio,
            input_path,
            [0, 0, 0],  # times
            pitch_shift,
            f0_method,
            self.index_path,
            index_rate,
            if_f0,
            filter_radius,
            self.tgt_sr,
            resample_sr,
            rms_mix_rate,
            self.version,
            protect,
            f0_file=None,
        )
        
        # 出力パスを生成
        if output_path is None:
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            basename = os.path.splitext(os.path.basename(input_path))[0]
            output_path = str(OUTPUT_DIR / f"{basename}_converted.wav")
        
        # 保存
        wavfile.write(output_path, self.tgt_sr, audio_opt)
        
        return {
            'success': True,
            'input': input_path,
            'output': output_path,
            'sample_rate': self.tgt_sr
        }
    
    def convert_folder(self, input_folder: str, output_folder: str = None,
                       **kwargs) -> dict:
        """
        フォルダ内の全音声を変換
        
        Args:
            input_folder: 入力フォルダ
            output_folder: 出力フォルダ
            **kwargs: convertメソッドに渡すパラメータ
        
        Returns:
            dict: 処理結果
        """
        if output_folder is None:
            output_folder = str(OUTPUT_DIR)
        
        os.makedirs(output_folder, exist_ok=True)
        
        audio_extensions = ('.wav', '.mp3', '.flac', '.m4a', '.ogg')
        files = [f for f in os.listdir(input_folder)
                 if f.lower().endswith(audio_extensions)]
        
        if not files:
            return {'success': False, 'error': 'No audio files found'}
        
        results = {
            'success': True,
            'input_folder': input_folder,
            'output_folder': output_folder,
            'files_processed': 0,
            'files': []
        }
        
        for filename in files:
            input_path = os.path.join(input_folder, filename)
            basename = os.path.splitext(filename)[0]
            output_path = os.path.join(output_folder, f"{basename}_converted.wav")
            
            try:
                result = self.convert(input_path, output_path, **kwargs)
                results['files_processed'] += 1
                results['files'].append(result)
                print(f"[OK] {filename}")
            except Exception as e:
                print(f"[ERROR] {filename}: {e}")
        
        return results


def get_available_models():
    """利用可能なモデル一覧を取得"""
    models = []
    
    # weightsフォルダ
    weights_dir = RVC_DIR / "weights"
    if weights_dir.exists():
        for f in weights_dir.iterdir():
            if f.suffix == ".pth" and f.name != ".gitignore":
                models.append({
                    'name': f.stem,
                    'path': str(f),
                    'type': 'weights'
                })
    
    # logsフォルダ（学習済み）
    logs_dir = RVC_DIR / "logs"
    if logs_dir.exists():
        for d in logs_dir.iterdir():
            if d.is_dir() and d.name != "mute":
                # インデックスファイルを探す
                index_files = list(d.glob("added_*.index")) + list(d.glob("trained_*.index"))
                if index_files:
                    models.append({
                        'name': d.name,
                        'path': str(RVC_DIR / "weights" / f"{d.name}.pth"),
                        'index': str(index_files[0]),
                        'type': 'trained'
                    })
    
    return models


# スタンドアロン実行用
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="RVC Voice Converter")
    parser.add_argument("input", help="Input audio file or folder")
    parser.add_argument("--model", "-m", required=True, help="Model path (.pth)")
    parser.add_argument("--index", "-i", default="", help="Index file (.index)")
    parser.add_argument("--output", "-o", help="Output path")
    parser.add_argument("--pitch", "-p", type=int, default=0, help="Pitch shift (semitones)")
    parser.add_argument("--f0-method", default="rmvpe", help="F0 extraction method")
    
    args = parser.parse_args()
    
    converter = VoiceConverter(args.model, args.index)
    
    if os.path.isdir(args.input):
        result = converter.convert_folder(args.input, args.output, pitch_shift=args.pitch)
    else:
        result = converter.convert(args.input, args.output, pitch_shift=args.pitch)
    
    print(f"\n[DONE] Processed: {result.get('files_processed', 1)} files")
