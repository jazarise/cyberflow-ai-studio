import logging
from .config import config

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self, bot):
        self.bot = bot
        
    async def notify_all(self, message: str):
        """Sends a plain text notification to all authorized users."""
        for user_id in config.authorized_users:
            try:
                await self.bot.send_message(chat_id=user_id, text=message)
            except Exception as e:
                logger.error(f"Failed to notify user {user_id}: {e}")
