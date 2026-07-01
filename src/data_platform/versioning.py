from typing import List, Any, Dict
from .models import Dataset, DatasetVersion
from .events import edp_events, EDPEvent, EDPEventType

class VersionManager:
    """Handles dataset version bumps and history."""
    
    def create_version(self, dataset: Dataset, author: str, row_count: int, schema_changes: List[str] = None) -> DatasetVersion:
        new_version_num = dataset.current_version + 1
        
        version = DatasetVersion(
            dataset_id=dataset.dataset_id,
            version_number=new_version_num,
            author=author,
            row_count=row_count,
            schema_changes=schema_changes or []
        )
        
        dataset.current_version = new_version_num
        dataset.versions.append(version)
        
        edp_events.emit(EDPEvent(
            event_type=EDPEventType.DATASET_VERSION_CREATED,
            dataset_id=dataset.dataset_id,
            version=new_version_num,
            payload={"author": author}
        ))
        
        return version
