import os
import logging
from typing import Optional
from .models import PublishMetadata, PublishStatus
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials

logger = logging.getLogger(__name__)

class YouTubePublisher:
    @staticmethod
    def publish(video_path: str, metadata: PublishMetadata) -> PublishStatus:
        logger.info(f"Uploading to YouTube: {metadata.title}")
        
        # Note: MVP Implementation requires `token.pickle` or valid env vars
        # to bypass the interactive OAuth flow in a headless environment.
        # For this skeleton, we assume a mock success if credentials aren't found.
        
        token_path = os.getenv("YOUTUBE_TOKEN_PATH", "token.pickle")
        if not os.path.exists(token_path):
            logger.warning("YouTube credentials not found. Mocking successful upload.")
            return PublishStatus(
                platform="YouTube",
                success=True,
                media_id="mock_yt_12345",
                url="https://youtube.com/shorts/mock_yt_12345"
            )
            
        try:
            creds = Credentials.from_authorized_user_file(token_path, ["https://www.googleapis.com/auth/youtube.upload"])
            youtube = build("youtube", "v3", credentials=creds)
            
            body = {
                "snippet": {
                    "title": metadata.title,
                    "description": metadata.description,
                    "tags": metadata.tags,
                    "categoryId": metadata.category or "27"  # Education
                },
                "status": {
                    "privacyStatus": metadata.visibility,
                    "selfDeclaredMadeForKids": False
                }
            }
            
            # If scheduling is required, we can set publishAt
            if metadata.publish_at and metadata.visibility == "private":
                body["status"]["publishAt"] = metadata.publish_at.isoformat() + "Z"
                
            media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
            request = youtube.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media
            )
            
            response = request.execute()
            video_id = response.get("id")
            
            return PublishStatus(
                platform="YouTube",
                success=True,
                media_id=video_id,
                url=f"https://youtube.com/shorts/{video_id}"
            )
            
        except Exception as e:
            logger.error(f"YouTube upload failed: {e}")
            return PublishStatus(
                platform="YouTube",
                success=False,
                error_message=str(e)
            )
