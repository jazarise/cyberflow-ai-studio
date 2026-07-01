import pytest
import os
import shutil
from src.voice.models import VoiceProfile, AudioResult, SpeechSegment
from src.voice.planner import VoicePlanner
from src.voice.provider import BaseVoiceProvider
from src.voice.cache import VoiceCache
from src.voice.manager import VoiceManager
from src.voice.providers.local import LocalProvider

@pytest.fixture
def clean_cache():
    cache_dir = "data/cache/voice"
    if os.path.exists(cache_dir):
        shutil.rmtree(cache_dir)
    yield
    if os.path.exists(cache_dir):
        shutil.rmtree(cache_dir)

def test_planner():
    planner = VoicePlanner()
    script = {
        "hook": "Hello!",
        "body": ["This is a test."],
        "cta": "Goodbye."
    }
    profile = VoiceProfile(language="en-US")
    segments = planner.plan(script, profile)
    assert len(segments) > 0
    texts = [s.text for s in segments]
    assert "Hello!" in texts
    assert "This is a test." in texts
    assert "Goodbye." in texts

def test_local_provider():
    provider = LocalProvider()
    profile = VoiceProfile()
    output_path = "test_output.wav"
    try:
        result = provider.generate_voice("Test audio", profile, output_path)
        assert os.path.exists(result.audio_path)
        assert result.duration_seconds > 0
    finally:
        if os.path.exists(output_path):
            os.remove(output_path)

def test_cache(clean_cache):
    cache = VoiceCache()
    profile = VoiceProfile()
    text = "Test cache"
    
    # Miss
    assert cache.get(text, profile) is None
    
    # Save
    dummy_audio_path = "dummy.wav"
    with open(dummy_audio_path, 'wb') as f:
        f.write(b"dummy audio data")
        
    try:
        result_to_cache = AudioResult(audio_path=dummy_audio_path, duration_seconds=1.0)
        cache.set(text, profile, result_to_cache)
        
        # Hit
        cached = cache.get(text, profile)
        assert cached is not None
        assert cached.duration_seconds == 1.0
        assert cached.audio_path != dummy_audio_path # Should be in cache dir
    finally:
        if os.path.exists(dummy_audio_path):
            os.remove(dummy_audio_path)

def test_manager_end_to_end(clean_cache):
    manager = VoiceManager()
    script = {"hook": "Manager test"}
    profile_data = {"provider": "local"}
    output_dir = "test_output_dir"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        result1 = manager.generate_voice_for_script(script, profile_data, output_dir)
        assert result1 is not None
        assert os.path.exists(result1.audio_path)
        assert manager.metrics.metrics["total_generations"] == 1
        assert manager.metrics.metrics["cache_misses"] == 1
        
        # Test Cache Hit
        result2 = manager.generate_voice_for_script(script, profile_data, output_dir)
        assert manager.metrics.metrics["total_generations"] == 2
        assert manager.metrics.metrics["cache_hits"] == 1
        assert result2.duration_seconds == result1.duration_seconds
    finally:
        shutil.rmtree(output_dir)
