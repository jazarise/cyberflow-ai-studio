import logging
from typing import Dict, Any, List
from .models import Dataset
from .versioning import VersionManager

logger = logging.getLogger(__name__)

class StorageManager:
    """Mocks physical storage operations (S3, Parquet, SQL)."""
    
    def __init__(self, version_manager: VersionManager):
        self.version_manager = version_manager
        self.mock_store = {}
        
    def write_data(self, dataset: Dataset, data: List[Dict[str, Any]], author: str):
        # MOCK Write
        logger.info(f"Writing {len(data)} rows to storage for {dataset.name}")
        self.mock_store[dataset.dataset_id] = data
        
        # Bump version
        self.version_manager.create_version(dataset, author, len(data))
        
    def read_data(self, dataset_id: str) -> List[Dict[str, Any]]:
        return self.mock_store.get(dataset_id, [])
