from .models import Dataset, DatasetMetadata

class MetadataManager:
    """Manages technical, operational, and business metadata for datasets."""
    
    def update_metadata(self, dataset: Dataset, metadata: DatasetMetadata):
        dataset.metadata = metadata
        # In a real system, we would store this update in a metadata store.
