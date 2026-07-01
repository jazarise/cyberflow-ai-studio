from pydantic_settings import BaseSettings

class KnowledgeConfig(BaseSettings):
    base_dir: str = "knowledge_base"
    max_retrieval_results: int = 3
    
    class Config:
        env_prefix = "CYBERFLOW_KNOWLEDGE_"
