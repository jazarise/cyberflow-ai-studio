from .models import PlatformMetrics
import random
from datetime import datetime

class YouTubeCollector:
    @staticmethod
    def fetch_metrics(video_id: str, is_mock: bool = True) -> PlatformMetrics:
        if not is_mock:
            # Here we would call the official YouTube Data API
            pass
            
        return PlatformMetrics(
            platform_name="youtube",
            views=random.randint(100, 10000),
            likes=random.randint(10, 500),
            comments=random.randint(0, 50),
            shares=random.randint(0, 20),
            average_view_duration_seconds=random.uniform(15.0, 45.0),
            retention_percentage=random.uniform(30.0, 85.0),
            collected_at=datetime.utcnow()
        )
