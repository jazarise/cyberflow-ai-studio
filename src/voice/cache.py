import hashlib
import json
import os
import shutil
import logging
from typing import Optional
from .models import VoiceProfile, AudioResult

logger = logging.getLogger(__name__)

class VoiceCache:
    def __init__(self, cache_dir: str = "data/cache/voice"):
        self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)

    def _generate_key(self, text: str, profile: VoiceProfile) -> str:
        # Create a deterministic string of parameters
        data = {
            "text": text,
            "provider": profile.provider,
            "voice": profile.voice,
            "language": profile.language,
            "speed": profile.speed,
            "pitch": profile.pitch
        }
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode('utf-8')).hexdigest()

    def get(self, text: str, profile: VoiceProfile) -> Optional[AudioResult]:
        key = self._generate_key(text, profile)
        cached_audio_path = os.path.join(self.cache_dir, f"{key}.wav")
        cached_meta_path = os.path.join(self.cache_dir, f"{key}.json")
        
        if os.path.exists(cached_audio_path) and os.path.exists(cached_meta_path):
            try:
                with open(cached_meta_path, 'r') as f:
                    meta = json.load(f)
                logger.info(f"Voice cache hit for key {key}")
                return AudioResult(
                    audio_path=cached_audio_path,
                    duration_seconds=meta.get("duration_seconds", 0.0),
                    format=meta.get("format", "wav"),
                    sample_rate=meta.get("sample_rate", 44100),
                    channels=meta.get("channels", 1)
                )
            except Exception as e:
                logger.warning(f"Failed to read cache metadata for {key}: {e}")
                return None
        return None

    def set(self, text: str, profile: VoiceProfile, result: AudioResult) -> str:
        key = self._generate_key(text, profile)
        cached_audio_path = os.path.join(self.cache_dir, f"{key}.wav")
        cached_meta_path = os.path.join(self.cache_dir, f"{key}.json")
        
        try:
            # Copy the audio file into the cache
            if result.audio_path != cached_audio_path:
                shutil.copy2(result.audio_path, cached_audio_path)
            
            # Save metadata
            meta = {
                "duration_seconds": result.duration_seconds,
                "format": result.format,
                "sample_rate": result.sample_rate,
                "channels": result.channels
            }
            with open(cached_meta_path, 'w') as f:
                json.dump(meta, f)
                
            logger.info(f"Voice cached for key {key}")
        except Exception as e:
            logger.error(f"Failed to write voice cache for {key}: {e}")
            
        return cached_audio_path
