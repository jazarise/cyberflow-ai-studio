from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, SecretStr

class Secrets(BaseSettings):
    gemini_api_key: SecretStr = Field(default=SecretStr("mock_key"), description="Google Gemini API Key")
    telegram_bot_token: SecretStr = Field(default=SecretStr("mock_token"), description="Telegram Bot Token")
    
    youtube_client_id: SecretStr = Field(default=SecretStr(""), description="YouTube Client ID")
    youtube_client_secret: SecretStr = Field(default=SecretStr(""), description="YouTube Client Secret")
    
    instagram_access_token: SecretStr = Field(default=SecretStr(""), description="Instagram Graph API Token")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    def __str__(self):
        return "Secrets(***)"

secrets = Secrets()
