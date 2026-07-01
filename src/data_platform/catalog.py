from typing import Dict, List, Optional
from .models import Dataset
from .events import edp_events, EDPEvent, EDPEventType

class DataCatalog:
    """Central registry of all datasets in the platform."""
    
    def __init__(self):
        self._datasets: Dict[str, Dataset] = {}

    def register_dataset(self, dataset: Dataset):
        self._datasets[dataset.dataset_id] = dataset
        edp_events.emit(EDPEvent(
            event_type=EDPEventType.CATALOG_UPDATED,
            dataset_id=dataset.dataset_id,
            tenant_id=dataset.tenant_id,
            payload={"action": "register", "name": dataset.name}
        ))

    def get_dataset(self, dataset_id: str) -> Optional[Dataset]:
        return self._datasets.get(dataset_id)

    def list_datasets(self, tenant_id: str = None) -> List[Dataset]:
        if tenant_id:
            return [ds for ds in self._datasets.values() if ds.tenant_id == tenant_id]
        return list(self._datasets.values())
