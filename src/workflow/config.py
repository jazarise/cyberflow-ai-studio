import os
from typing import Optional

class WorkflowConfig:
    def __init__(self):
        self.db_path = os.environ.get("WORKFLOW_DB_PATH", "workflow.db")
        self.telegram_bot_token: Optional[str] = os.environ.get("TELEGRAM_BOT_TOKEN")
        self.telegram_chat_id: Optional[str] = os.environ.get("TELEGRAM_CHAT_ID")

config = WorkflowConfig()
