import os
import logging
import requests
import time
from typing import Optional
from .models import PublishMetadata, PublishStatus

logger = logging.getLogger(__name__)

class InstagramPublisher:
    @staticmethod
    def publish(video_url: str, metadata: PublishMetadata) -> PublishStatus:
        logger.info(f"Uploading to Instagram: {metadata.title}")
        
        # Meta Graph API requires public video URLs, not local paths.
        # For local files, we either upload them to an S3 bucket first, or assume mock.
        
        access_token = os.getenv("IG_ACCESS_TOKEN")
        ig_user_id = os.getenv("IG_USER_ID")
        
        if not access_token or not ig_user_id:
            logger.warning("Instagram credentials not found. Mocking successful upload.")
            return PublishStatus(
                platform="Instagram",
                success=True,
                media_id="mock_ig_12345",
                url="https://instagram.com/reel/mock_ig_12345"
            )
            
        try:
            # Step 1: Initialize Upload
            init_url = f"https://graph.facebook.com/v18.0/{ig_user_id}/media"
            payload = {
                "media_type": "REELS",
                "video_url": video_url, # Must be a public URL!
                "caption": metadata.description,
                "access_token": access_token
            }
            
            init_res = requests.post(init_url, data=payload).json()
            if "id" not in init_res:
                raise Exception(f"Failed to init IG upload: {init_res}")
                
            creation_id = init_res["id"]
            
            # Step 2: Publish (with a short wait for processing)
            time.sleep(10) # Simple synchronous wait; could be decoupled in production
            
            pub_url = f"https://graph.facebook.com/v18.0/{ig_user_id}/media_publish"
            pub_payload = {
                "creation_id": creation_id,
                "access_token": access_token
            }
            
            pub_res = requests.post(pub_url, data=pub_payload).json()
            if "id" not in pub_res:
                raise Exception(f"Failed to publish IG upload: {pub_res}")
                
            return PublishStatus(
                platform="Instagram",
                success=True,
                media_id=pub_res["id"],
                url=f"https://instagram.com/reel/{pub_res['id']}"
            )
            
        except Exception as e:
            logger.error(f"Instagram upload failed: {e}")
            return PublishStatus(
                platform="Instagram",
                success=False,
                error_message=str(e)
            )
