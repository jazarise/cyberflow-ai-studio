from typing import List, Dict
from .catalog import DataCatalog
from .models import Dataset

class DiscoveryEngine:
    """Enables search across the data catalog."""
    
    def __init__(self, catalog: DataCatalog):
        self.catalog = catalog
        
    def search_by_tag(self, tag: str, tenant_id: str = None) -> List[Dataset]:
        datasets = self.catalog.list_datasets(tenant_id)
        return [ds for ds in datasets if tag in ds.metadata.tags]
        
    def search_by_name(self, query: str, tenant_id: str = None) -> List[Dataset]:
        datasets = self.catalog.list_datasets(tenant_id)
        return [ds for ds in datasets if query.lower() in ds.name.lower()]
