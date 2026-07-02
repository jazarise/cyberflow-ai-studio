from typing import Type, TypeVar, Optional, Dict, Any
from pydantic import BaseModel
from src.ai.provider import AIProvider, AIFactory

T = TypeVar('T', bound=BaseModel)

class LocalClient(AIProvider):
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path
        
    def generate_structured_output(self, prompt: str, schema: Type[T], system_prompt: Optional[str] = None) -> T:
        print("[Local Stub] generating structured output...")
        return schema() # Stub implementation
        
    def search_topic(self, topic: str) -> Dict[str, Any]:
        return {"notes": "Stub Local notes", "sources": []}
        
    def verify_fact(self, claim: str, context: str) -> Dict[str, Any]:
        return {"is_accurate": True, "explanation": "Stub Local verification"}

AIFactory.register_provider("local", LocalClient)
