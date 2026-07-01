import os

class PublishingConfig:
    def __init__(self):
        self.youtube_client_secret_file = os.environ.get("YOUTUBE_CLIENT_SECRET_FILE", "client_secrets.json")
        self.instagram_access_token = os.environ.get("INSTAGRAM_ACCESS_TOKEN", "mock_ig_token")
        self.instagram_account_id = os.environ.get("INSTAGRAM_ACCOUNT_ID", "mock_ig_account_id")
        
        # SQLite DB path
        self.db_path = os.environ.get("PUBLISHING_DB_PATH", "publishing.db")

config = PublishingConfig()
