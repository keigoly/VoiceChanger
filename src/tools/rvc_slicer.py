"""
RVC Audio Slicer - 高品質データセット分割ツール
RVC公式のaudio-slicerアルゴリズムを参考に実装

RMSベースの無音検出で自然な分割点を検出
"""
import numpy as np
import librosa
import soundfile as sf
import os
from pathlib import Path

# パス設定
# EXE化時のパス解決対応
import sys
if getattr(sys, 'frozen', False):
    # EXE化時：実行ファイルのディレクトリをプロジェクトルートとして使用
    PROJECT_DIR = Path(sys.executable).parent
else:
    # 通常実行時
    SCRIPT_DIR = Path(__file__).parent
    PROJECT_DIR = SCRIPT_DIR.parent.parent  # vocal_change フォルダ

OUTPUT_BASE_DIR = PROJECT_DIR / "output" / "sliced"


class AudioSlicer:
    """RVC用 高精度オーディオスライサー"""
    
    def __init__(
        self,
        sr: int = 40000,
        threshold: float = -40.0,  # dB
        min_length: float = 3.0,   # 秒
        max_length: float = 10.0,  # 秒
        min_silence: float = 0.3,  # 秒
        hop_size: int = 10,        # ms
    ):
        self.sr = sr
        self.threshold = threshold
        self.min_length = min_length
        self.max_length = max_length
        self.min_silence = min_silence
        self.hop_size = hop_size
        
        # 内部パラメータ
        self.hop_samples = int(sr * hop_size / 1000)
        self.min_samples = int(sr * min_length)
        self.max_samples = int(sr * max_length)
        self.min_silence_samples = int(sr * min_silence)
    
    def _get_rms(self, audio: np.ndarray) -> np.ndarray:
        """RMS（二乗平均平方根）を計算"""
        length = len(audio) // self.hop_samples
        rms = np.zeros(length)
        
        for i in range(length):
            start = i * self.hop_samples
            end = start + self.hop_samples
            rms[i] = np.sqrt(np.mean(audio[start:end] ** 2))
        
        return rms
    
    def _rms_to_db(self, rms: np.ndarray) -> np.ndarray:
        """RMSをdBに変換"""
        return 20 * np.log10(np.maximum(rms, 1e-10))
    
    def _find_silence_regions(self, rms_db: np.ndarray) -> list:
        """無音領域を検出"""
        is_silent = rms_db < self.threshold
        
        regions = []
        start = None
        
        for i, silent in enumerate(is_silent):
            if silent and start is None:
                start = i
            elif not silent and start is not None:
                # 無音領域の終了
                length = (i - start) * self.hop_samples
                if length >= self.min_silence_samples:
                    regions.append((start, i))
                start = None
        
        # 最後まで無音の場合
        if start is not None:
            length = (len(is_silent) - start) * self.hop_samples
            if length >= self.min_silence_samples:
                regions.append((start, len(is_silent)))
        
        return regions
    
    def _find_split_points(self, audio: np.ndarray) -> list:
        """分割点を検出"""
        rms = self._get_rms(audio)
        rms_db = self._rms_to_db(rms)
        
        silence_regions = self._find_silence_regions(rms_db)
        
        # 無音領域の中心を分割点とする
        split_points = []
        for start, end in silence_regions:
            center = (start + end) // 2
            sample_pos = center * self.hop_samples
            split_points.append(sample_pos)
        
        return split_points
    
    def slice_audio(self, audio: np.ndarray) -> list:
        """
        音声を分割
        
        Returns:
            list of (start_sample, end_sample, duration_sec)
        """
        split_points = self._find_split_points(audio)
        
        # 分割点がない場合
        if not split_points:
            return [(0, len(audio), len(audio) / self.sr)]
        
        chunks = []
        current_start = 0
        current_end = 0
        
        for point in split_points:
            potential_length = point - current_start
            
            if potential_length >= self.max_samples:
                # 最大長を超える場合は現在位置まで保存
                if current_end > current_start and (current_end - current_start) >= self.min_samples:
                    chunks.append((current_start, current_end, (current_end - current_start) / self.sr))
                current_start = current_end
            
            if potential_length >= self.min_samples:
                current_end = point
        
        # 最後のチャンク
        remaining = len(audio) - current_start
        if remaining >= self.min_samples:
            chunks.append((current_start, len(audio), remaining / self.sr))
        elif chunks and remaining > 0:
            # 残りが短い場合は前のチャンクに追加
            last = chunks[-1]
            new_length = len(audio) - last[0]
            if new_length <= self.max_samples * 1.2:  # 20%のマージン
                chunks[-1] = (last[0], len(audio), new_length / self.sr)
        
        return chunks
    
    def preview(self, audio_path: str) -> dict:
        """
        分割プレビュー
        
        Returns:
            dict: {
                'total_duration': 総時間,
                'chunks': [(start, end, duration), ...],
                'chunk_count': チャンク数,
                'avg_duration': 平均長さ
            }
        """
        audio, sr = librosa.load(audio_path, sr=self.sr, mono=True)
        chunks = self.slice_audio(audio)
        
        durations = [c[2] for c in chunks]
        
        return {
            'total_duration': len(audio) / self.sr,
            'chunks': chunks,
            'chunk_count': len(chunks),
            'avg_duration': np.mean(durations) if durations else 0,
            'min_duration': min(durations) if durations else 0,
            'max_duration': max(durations) if durations else 0,
        }
    
    def process_file(self, input_path: str, output_dir: str, prefix: str = None) -> list:
        """
        ファイルを分割して保存
        
        Returns:
            list: 保存されたファイルパスのリスト
        """
        audio, sr = librosa.load(input_path, sr=self.sr, mono=True)
        chunks = self.slice_audio(audio)
        
        if prefix is None:
            prefix = Path(input_path).stem
        
        os.makedirs(output_dir, exist_ok=True)
        
        saved_files = []
        for i, (start, end, duration) in enumerate(chunks, 1):
            chunk_audio = audio[start:end]
            output_path = os.path.join(output_dir, f"{prefix}_{i:03d}.wav")
            sf.write(output_path, chunk_audio, self.sr)
            saved_files.append((output_path, duration))
        
        return saved_files
    
    def slice_file(self, input_path: str) -> list:
        """
        ファイルを読み込んでチャンクに分割（保存はしない）
        
        Returns:
            list of tuple: (audio_data, duration_sec)
        """
        audio, sr = librosa.load(input_path, sr=self.sr, mono=True)
        chunks_info = self.slice_audio(audio)
        
        chunks = []
        for start, end, duration in chunks_info:
            chunk_audio = audio[start:end]
            chunks.append((chunk_audio, duration))
        
        return chunks
    
    def save_chunk(self, chunk: tuple, output_path: str):
        """
        チャンクを保存
        
        Args:
            chunk: (audio_data, duration) のタプル
            output_path: 出力パス
        """
        audio_data, duration = chunk
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        sf.write(output_path, audio_data, self.sr)

    
    def process_folder(self, input_folder: str, output_dir: str = None) -> dict:
        """
        フォルダ内の全ファイルを処理
        
        Returns:
            dict: 処理結果
        """
        folder_name = os.path.basename(input_folder.rstrip(os.sep))
        
        if output_dir is None:
            output_dir = str(OUTPUT_BASE_DIR / f"{folder_name}_dataset")
        
        audio_extensions = ('.wav', '.mp3', '.flac', '.m4a', '.ogg')
        files = [f for f in os.listdir(input_folder) 
                 if f.lower().endswith(audio_extensions)]
        
        if not files:
            return {'success': False, 'error': 'No audio files found'}
        
        results = {
            'success': True,
            'input_folder': input_folder,
            'output_folder': output_dir,
            'files_processed': 0,
            'chunks_created': 0,
            'total_duration': 0,
            'files': []
        }
        
        for filename in files:
            input_path = os.path.join(input_folder, filename)
            try:
                saved = self.process_file(input_path, output_dir, folder_name)
                results['files_processed'] += 1
                results['chunks_created'] += len(saved)
                results['total_duration'] += sum(d for _, d in saved)
                results['files'].extend(saved)
            except Exception as e:
                print(f"[ERROR] {filename}: {e}")
        
        return results


# スタンドアロン実行用
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        input_path = sys.argv[1]
        
        slicer = AudioSlicer()
        
        if os.path.isdir(input_path):
            result = slicer.process_folder(input_path)
            print(f"\n[SUCCESS] Processed {result['files_processed']} files")
            print(f"[INFO] Created {result['chunks_created']} chunks")
            print(f"[INFO] Output: {result['output_folder']}")
        else:
            preview = slicer.preview(input_path)
            print(f"\n[PREVIEW] {input_path}")
            print(f"  Total: {preview['total_duration']:.1f}s")
            print(f"  Chunks: {preview['chunk_count']}")
            print(f"  Avg: {preview['avg_duration']:.1f}s")
