from src.voice.provider import BaseVoiceProvider
from src.voice.models import VoiceProfile, AudioResult
from typing import List
import os
import wave
import math
import struct

class LocalProvider(BaseVoiceProvider):
    def generate_voice(self, text: str, profile: VoiceProfile, output_path: str) -> AudioResult:
        # Mock TTS by generating a simple sine wave for the duration based on text length
        duration_seconds = max(1.0, len(text) * 0.05) 
        sample_rate = 44100
        freq = 440.0
        
        try:
            with wave.open(output_path, 'w') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(sample_rate)
                
                num_samples = int(duration_seconds * sample_rate)
                for i in range(num_samples):
                    value = int(32767.0 * math.sin(2.0 * math.pi * freq * i / sample_rate))
                    data = struct.pack('<h', value)
                    wav_file.writeframesraw(data)
        except Exception as e:
            raise RuntimeError(f"Local TTS generation failed: {e}")
            
        return AudioResult(
            audio_path=output_path,
            duration_seconds=duration_seconds,
            format="wav",
            sample_rate=sample_rate,
            channels=1
        )

    def get_supported_voices(self) -> List[str]:
        return ["local-voice-1", "local-piper-default"]
