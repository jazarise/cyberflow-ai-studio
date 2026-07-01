from abc import ABC, abstractmethod

class BaseTranslationProvider(ABC):
    def __init__(self, config: dict = None):
        self.config = config or {}

    @abstractmethod
    def translate(self, text: str, target_language: str) -> str:
        """
        Translates text to the target language.
        """
        pass
