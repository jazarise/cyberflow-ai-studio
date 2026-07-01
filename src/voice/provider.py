from abc import ABC, abstractmethod
from typing import List, Optional
from .models import VoiceProfile, SpeechSegment, AudioResult

class BaseVoiceProvider(ABC):
    def __init__(self, config: dict = None):
        self.config = config or {}

    @abstractmethod
    def generate_voice(self, text: str, profile: VoiceProfile, output_path: str) -> AudioResult:
        """
        Generates audio for the given text using the provided voice profile
        and saves it to the output path.
        """
        pass
    
    @abstractmethod
    def get_supported_voices(self) -> List[str]:
        """
        Returns a list of supported voices for this provider.
        """
        pass
