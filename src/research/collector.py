import logging
from typing import List
from .models import RawSourceData
from .providers.mock_providers import MockCVEProvider, MockGitHubProvider

logger = logging.getLogger(__name__)

class SourceCollector:
    def __init__(self):
        self.providers = [
            MockCVEProvider(),
            MockGitHubProvider()
        ]

    def collect_all(self) -> List[RawSourceData]:
        logger.info("Collecting data from all providers")
        data = []
        for provider in self.providers:
            try:
                data.extend(provider.collect())
            except Exception as e:
                logger.error(f"Provider failed: {e}")
                
        logger.info(f"Collected {len(data)} raw data items.")
        return data
