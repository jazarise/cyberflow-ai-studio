from .models import PlatformMetrics
import random
from datetime import datetime

class InstagramCollector:
    @staticmethod
    def fetch_metrics(media_id: str, is_mock: bool = True) -> PlatformMetrics:
        if not is_mock:
            # Here we would call the official Instagram Graph API
            pass
            
        return PlatformMetrics(
            platform_name="instagram",
            views=random.randint(500, 15000),
            likes=random.randint(50, 1000),
            comments=random.randint(5, 100),
            shares=random.randint(10, 200),
            average_view_duration_seconds=random.uniform(10.0, 30.0),
            retention_percentage=random.uniform(40.0, 90.0),
            collected_at=datetime.utcnow()
        )
