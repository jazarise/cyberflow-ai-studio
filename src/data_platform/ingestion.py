import logging
from typing import Dict, Any, List
from .models import Dataset, DatasetMetadata
from .events import edp_events, EDPEvent, EDPEventType
from .catalog import DataCatalog
from .storage import StorageManager
from .quality import QualityValidator
from .schema import SchemaRegistry
from .lineage import LineageTracker

logger = logging.getLogger(__name__)

class IngestionManager:
    """Orchestrates bringing data into the platform."""
    
    def __init__(self, catalog: DataCatalog, storage: StorageManager, quality: QualityValidator, schema: SchemaRegistry, lineage: LineageTracker):
        self.catalog = catalog
        self.storage = storage
        self.quality = quality
        self.schema_registry = schema
        self.lineage = lineage

    def ingest_dataset(self, dataset: Dataset, data: List[Dict[str, Any]], author: str):
        try:
            logger.info(f"Ingesting dataset {dataset.name}...")
            
            # 1. Register in catalog if new
            if not self.catalog.get_dataset(dataset.dataset_id):
                self.catalog.register_dataset(dataset)
                
            # 2. Quality validation
            report = self.quality.evaluate(dataset, data)
            if report.overall_score < 0.5:
                raise ValueError("Data quality below acceptable ingestion threshold (0.5).")
                
            # 3. Schema validation against metadata if exists
            if dataset.metadata.technical_schema:
                for row in data:
                    if not self.schema_registry.validate_schema(row, dataset.metadata.technical_schema):
                        edp_events.emit(EDPEvent(
                            event_type=EDPEventType.SCHEMA_CONFLICT,
                            dataset_id=dataset.dataset_id
                        ))
                        raise ValueError("Schema validation failed during ingestion.")
            
            # 4. Storage and Versioning
            self.storage.write_data(dataset, data, author)
            
            edp_events.emit(EDPEvent(
                event_type=EDPEventType.DATASET_INGESTED,
                dataset_id=dataset.dataset_id,
                tenant_id=dataset.tenant_id
            ))
            
        except Exception as e:
            logger.error(f"Ingestion failed: {e}")
            edp_events.emit(EDPEvent(
                event_type=EDPEventType.INGESTION_FAILED,
                dataset_id=dataset.dataset_id,
                payload={"error": str(e)}
            ))
            raise
