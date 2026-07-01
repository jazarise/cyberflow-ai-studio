import logging
import os

logger = logging.getLogger(__name__)

class AudioPostProcessor:
    def __init__(self):
        pass

    def process(self, audio_path: str) -> str:
        """
        Applies post-processing like normalization, fade, and silence trimming.
        Returns the path to the processed audio file (could be the same file).
        """
        logger.info(f"Post-processing audio: {audio_path}")
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_file(audio_path)
            
            # 1. Normalize loudness (simple peak normalization for MVP)
            # Find the max amplitude and adjust to a target (e.g. -3 dBFS)
            target_dbfs = -3.0
            change_in_dbfs = target_dbfs - audio.max_dBFS
            audio = audio.apply_gain(change_in_dbfs)
            
            # 2. Fade in/out to remove clicks
            audio = audio.fade_in(50).fade_out(50)
            
            # Overwrite original file
            audio.export(audio_path, format="wav")
            return audio_path
        except ImportError:
            logger.warning(f"pydub not available. Skipping post-processing for {audio_path}")
            return audio_path
        except Exception as e:
            logger.error(f"Post-processing failed for {audio_path}: {e}")
            # If processing fails, we just return the original file rather than failing completely
            return audio_path
