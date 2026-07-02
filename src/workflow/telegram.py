import httpx
from src.workflow.config import config
import logging

class TelegramNotifier:
    def __init__(self):
        self.bot_token = config.telegram_bot_token
        self.chat_id = config.telegram_chat_id
        
    async def send_message(self, message: str) -> bool:
        if not self.bot_token or not self.chat_id:
            logging.warning("Telegram bot token or chat ID not configured, skipping notification.")
            return False
            
        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "HTML"
        }
        try:
            async with httpx.AsyncClient() as client:
                res = await client.post(url, json=payload, timeout=10.0)
                return res.status_code == 200
        except Exception as e:
            logging.error(f"Failed to send Telegram notification: {e}")
            return False
