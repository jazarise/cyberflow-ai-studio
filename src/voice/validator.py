import os
import wave
import logging

logger = logging.getLogger(__name__)

class VoiceValidator:
    def __init__(self):
        pass

    def validate(self, audio_path: str) -> bool:
        """
        Validates that the generated audio file is valid, has content,
        and matches expected properties.
        """
        if not os.path.exists(audio_path):
            logger.error(f"Validation failed: Audio file not found at {audio_path}")
            return False
            
        file_size = os.path.getsize(audio_path)
        if file_size < 1024: # Less than 1KB is likely an error
            logger.error(f"Validation failed: Audio file too small ({file_size} bytes)")
            return False
            
        try:
            with wave.open(audio_path, 'r') as wav_file:
                channels = wav_file.getnchannels()
                sample_rate = wav_file.getframerate()
                frames = wav_file.getnframes()
                duration = frames / float(sample_rate)
                
                if duration < 0.5:
                    logger.warning(f"Validation warning: Audio very short ({duration}s)")
                
                if channels > 2:
                    logger.error(f"Validation failed: Unexpected number of channels ({channels})")
                    return False
        except Exception as e:
            logger.error(f"Validation failed: Could not read WAV properties: {e}")
            return False
            
        return True
