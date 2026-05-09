#!/usr/bin/env python3
"""
VoiceKey — 声纹密钥 (Voiceprint Authentication)
Speaker verification for Telegram bot security.

Uses resemblyzer (GE2E model) for speaker embedding extraction
and cosine similarity for verification.

Zero AI cost — runs entirely on local CPU.

Usage:
    # Register voiceprint from audio files
    python voicekey.py register --audio voice1.ogg voice2.ogg --owner "YourName"
    
    # Verify a voice against stored voiceprint
    python voicekey.py verify --audio test.ogg
    
    # As a Python module
    from voicekey import VoiceKey
    vk = VoiceKey()
    vk.register(["voice1.ogg", "voice2.ogg"], owner="YourName")
    is_owner, score = vk.verify("test.ogg")
"""

import os
import json
import tempfile
import argparse
import numpy as np
from pathlib import Path
from datetime import datetime

# Lazy imports to speed up module load when not needed
_encoder = None

def _get_encoder():
    """Lazy-load the voice encoder model (first call takes ~1s)."""
    global _encoder
    if _encoder is None:
        from resemblyzer import VoiceEncoder
        _encoder = VoiceEncoder()
    return _encoder


def _audio_to_wav(audio_path: str) -> str:
    """Convert any audio format to 16kHz mono WAV for processing."""
    from pydub import AudioSegment
    
    ext = Path(audio_path).suffix.lower()
    if ext in ('.ogg', '.oga'):
        audio = AudioSegment.from_ogg(audio_path)
    elif ext == '.mp3':
        audio = AudioSegment.from_mp3(audio_path)
    elif ext == '.wav':
        return audio_path  # already wav
    elif ext in ('.m4a', '.aac'):
        audio = AudioSegment.from_file(audio_path, format=ext.lstrip('.'))
    else:
        audio = AudioSegment.from_file(audio_path)
    
    # Convert to 16kHz mono
    audio = audio.set_frame_rate(16000).set_channels(1)
    
    tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
    audio.export(tmp.name, format='wav')
    return tmp.name


def _extract_embedding(audio_path: str) -> np.ndarray:
    """Extract voice embedding from an audio file."""
    from resemblyzer import preprocess_wav
    
    encoder = _get_encoder()
    
    wav_path = _audio_to_wav(audio_path)
    wav = preprocess_wav(wav_path)
    
    # Cleanup temp file
    if wav_path != audio_path:
        os.unlink(wav_path)
    
    if len(wav) < 1600:  # Less than 0.1s
        raise ValueError(f"Audio too short: {len(wav)/16000:.1f}s (need >0.1s)")
    
    return encoder.embed_utterance(wav)


class VoiceKey:
    """
    Speaker verification using voice embeddings.
    
    Attributes:
        data_dir: Directory to store voiceprint data
        threshold: Cosine similarity threshold for verification (default: 0.75)
        voiceprint: The registered owner's voice embedding (256-dim vector)
    """
    
    def __init__(self, data_dir: str = None, threshold: float = 0.75):
        if data_dir is None:
            data_dir = os.path.expanduser("~/.hermes/voiceprint")
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.threshold = threshold
        self.voiceprint = None
        self.metadata = {}
        self._load()
    
    def _load(self):
        """Load existing voiceprint if available."""
        vp_path = self.data_dir / "voiceprint.npy"
        meta_path = self.data_dir / "voiceprint_meta.json"
        
        if vp_path.exists():
            self.voiceprint = np.load(str(vp_path))
            if meta_path.exists():
                with open(meta_path) as f:
                    self.metadata = json.load(f)
                self.threshold = self.metadata.get("threshold", self.threshold)
    
    @property
    def is_registered(self) -> bool:
        """Check if a voiceprint is registered."""
        return self.voiceprint is not None
    
    def register(self, audio_paths: list, owner: str = "owner") -> dict:
        """
        Register a voiceprint from multiple audio samples.
        
        Args:
            audio_paths: List of audio file paths (ogg, mp3, wav, etc.)
            owner: Name of the voiceprint owner
            
        Returns:
            dict with registration results
        """
        embeddings = []
        results = []
        
        for path in audio_paths:
            try:
                embed = _extract_embedding(path)
                embeddings.append(embed)
                results.append({"file": os.path.basename(path), "status": "ok"})
            except Exception as e:
                results.append({"file": os.path.basename(path), "status": "error", "error": str(e)})
        
        if not embeddings:
            raise ValueError("No valid audio samples provided")
        
        # Average embeddings and normalize
        voiceprint = np.mean(embeddings, axis=0)
        voiceprint = voiceprint / np.linalg.norm(voiceprint)
        
        # Save
        np.save(str(self.data_dir / "voiceprint.npy"), voiceprint)
        
        self.metadata = {
            "owner": owner,
            "samples_used": len(embeddings),
            "embedding_dim": int(voiceprint.shape[0]),
            "threshold": self.threshold,
            "created": datetime.now().isoformat(),
        }
        with open(self.data_dir / "voiceprint_meta.json", "w") as f:
            json.dump(self.metadata, f, indent=2)
        
        self.voiceprint = voiceprint
        
        # Self-test
        similarities = []
        for embed in embeddings:
            sim = float(np.dot(voiceprint, embed / np.linalg.norm(embed)))
            similarities.append(sim)
        
        return {
            "owner": owner,
            "samples": len(embeddings),
            "self_test_scores": similarities,
            "min_score": min(similarities),
            "details": results,
        }
    
    def verify(self, audio_path: str) -> tuple:
        """
        Verify if an audio sample matches the registered voiceprint.
        
        Args:
            audio_path: Path to audio file to verify
            
        Returns:
            tuple: (is_verified: bool, similarity_score: float)
        """
        if not self.is_registered:
            raise RuntimeError("No voiceprint registered. Call register() first.")
        
        embed = _extract_embedding(audio_path)
        embed = embed / np.linalg.norm(embed)
        
        similarity = float(np.dot(self.voiceprint, embed))
        is_verified = similarity >= self.threshold
        
        return is_verified, similarity
    
    def get_info(self) -> dict:
        """Get voiceprint registration info."""
        if not self.is_registered:
            return {"registered": False}
        return {
            "registered": True,
            **self.metadata,
        }


def main():
    parser = argparse.ArgumentParser(
        description="VoiceKey — Speaker verification for security"
    )
    sub = parser.add_subparsers(dest="command")
    
    # Register
    reg = sub.add_parser("register", help="Register voiceprint from audio files")
    reg.add_argument("--audio", nargs="+", required=True, help="Audio files (ogg/mp3/wav)")
    reg.add_argument("--owner", default="owner", help="Owner name")
    reg.add_argument("--data-dir", default=None, help="Data directory")
    reg.add_argument("--threshold", type=float, default=0.75, help="Verification threshold")
    
    # Verify
    ver = sub.add_parser("verify", help="Verify audio against voiceprint")
    ver.add_argument("--audio", required=True, help="Audio file to verify")
    ver.add_argument("--data-dir", default=None, help="Data directory")
    
    # Info
    sub.add_parser("info", help="Show voiceprint info")
    
    args = parser.parse_args()
    
    if args.command == "register":
        vk = VoiceKey(data_dir=args.data_dir, threshold=args.threshold)
        result = vk.register(args.audio, owner=args.owner)
        print(f"Registered voiceprint for: {result['owner']}")
        print(f"Samples used: {result['samples']}")
        print(f"Self-test scores: {[f'{s:.4f}' for s in result['self_test_scores']]}")
        print(f"Min score: {result['min_score']:.4f} (threshold: {args.threshold})")
        
    elif args.command == "verify":
        vk = VoiceKey(data_dir=getattr(args, 'data_dir', None))
        is_ok, score = vk.verify(args.audio)
        status = "PASS" if is_ok else "FAIL"
        print(f"[{status}] Similarity: {score:.4f} (threshold: {vk.threshold})")
        
    elif args.command == "info":
        vk = VoiceKey()
        info = vk.get_info()
        for k, v in info.items():
            print(f"  {k}: {v}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
