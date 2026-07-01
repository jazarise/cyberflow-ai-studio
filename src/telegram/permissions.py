import os
import logging

logger = logging.getLogger(__name__)

class Permissions:
    @staticmethod
    def is_authorized(user_id: int) -> bool:
        allowed_str = os.getenv("ALLOWED_TELEGRAM_USERS", "")
        if not allowed_str:
            logger.warning("No ALLOWED_TELEGRAM_USERS set, allowing all for MVP!")
            return True
            
        allowed_users = [int(u.strip()) for u in allowed_str.split(",") if u.strip().isdigit()]
        return user_id in allowed_users
