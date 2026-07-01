import os
from typing import List

class TelegramConfig:
    def __init__(self):
        self.bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "mock_token")
        
        # Comma-separated list of authorized user IDs
        auth_users_str = os.environ.get("TELEGRAM_AUTH_USERS", "123456789")
        self.authorized_users: List[int] = [
            int(uid.strip()) for uid in auth_users_str.split(",") if uid.strip().isdigit()
        ]

config = TelegramConfig()
