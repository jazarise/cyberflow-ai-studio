from abc import ABC, abstractmethod
from typing import Type, TypeVar, Optional, Dict, Any
from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)

class AIProvider(ABC):
    """Base class for all AI providers."""
    
    @abstractmethod
    def generate_structured_output(self, prompt: str, schema: Type[T], system_prompt: Optional[str] = None) -> T:
        pass
        
    @abstractmethod
    def perform_research(self, topic: str) -> list[dict]:
        pass
        
    @abstractmethod
    def verify_facts(self, script: str, knowledge_chunks: list[dict]) -> list[dict]:
        pass

class AIFactory:
    """Resolves and instantiates the correct AI Provider."""
    
    _providers = {}
    
    @classmethod
    def register_provider(cls, name: str, provider_class: Type[AIProvider]):
        cls._providers[name] = provider_class
        
    @classmethod
    def get_provider(cls, name: str = "gemini", **kwargs) -> AIProvider:
        provider_class = cls._providers.get(name.lower())
        if not provider_class:
            raise ValueError(f"AI Provider '{name}' is not registered.")
        return provider_class(**kwargs)
