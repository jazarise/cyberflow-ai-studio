from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    # App Config
    environment: str = Field(default="development", description="Running environment")
    debug: bool = Field(default=False, description="Enable debug mode")
    
    # DB Config
    database_path: str = Field(default="cyberflow.db")
    backup_dir: str = Field(default="backups")
    
    # Feature Flags
    enable_youtube_publishing: bool = Field(default=False)
    enable_instagram_publishing: bool = Field(default=False)
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
