import logging
import os
import time
from typing import Dict, Any, List
from .models import VoiceProfile, AudioResult, SpeechSegment
from .planner import VoicePlanner
from .registry import VoiceProviderRegistry
from .postprocessor import AudioPostProcessor
from .validator import VoiceValidator
from .cache import VoiceCache
from .metrics import VoiceMetrics

logger = logging.getLogger(__name__)

class VoiceManager:
    def __init__(self):
        self.planner = VoicePlanner()
        self.registry = VoiceProviderRegistry()
        self.postprocessor = AudioPostProcessor()
        self.validator = VoiceValidator()
        self.cache = VoiceCache()
        self.metrics = VoiceMetrics()

    def generate_voice_for_script(self, script: Dict[str, Any], profile_data: Dict[str, Any], output_dir: str) -> AudioResult:
        """
        Orchestrates the entire voice generation pipeline.
        """
        profile = VoiceProfile(**profile_data)
        
        # 1. Planning
        segments = self.planner.plan(script, profile)
        full_text = " ".join([s.text for s in segments if s.text])
        
        start_time = time.time()
        success = False
        cache_hit = False
        result = None
        
        try:
            # 2. Caching
            cached_result = self.cache.get(full_text, profile)
            if cached_result:
                result = cached_result
                cache_hit = True
                success = True
            else:
                # 3. Generation
                provider = self.registry.get_provider(profile.provider)
                
                # We could generate each segment separately and concatenate, 
                # but for MVP we'll just generate the full text at once.
                raw_audio_path = os.path.join(output_dir, f"raw_voice_{int(time.time())}.wav")
                result = provider.generate_voice(full_text, profile, raw_audio_path)
                
                # 4. Post-processing
                processed_path = self.postprocessor.process(result.audio_path)
                result.audio_path = processed_path
                
                # 5. Validation
                if not self.validator.validate(result.audio_path):
                    raise RuntimeError(f"Voice validation failed for {result.audio_path}")
                
                # 6. Save to cache
                self.cache.set(full_text, profile, result)
                success = True
                
        except Exception as e:
            logger.error(f"Voice generation failed: {e}")
            raise e
        finally:
            latency_ms = (time.time() - start_time) * 1000
            self.metrics.record_generation(
                latency_ms=latency_ms,
                chars=len(full_text),
                cache_hit=cache_hit,
                success=success
            )
            
        return result
