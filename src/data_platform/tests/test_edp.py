import pytest
from src.data_platform.models import Dataset, DatasetMetadata, SecurityClassification, AccessLevel, LineageNode
from src.data_platform.catalog import DataCatalog
from src.data_platform.versioning import VersionManager
from src.data_platform.storage import StorageManager
from src.data_platform.quality import QualityValidator
from src.data_platform.schema import SchemaRegistry
from src.data_platform.lineage import LineageTracker
from src.data_platform.ingestion import IngestionManager
from src.data_platform.access import AccessControl
from src.data_platform.discovery import DiscoveryEngine

@pytest.fixture
def edp_setup():
    catalog = DataCatalog()
    version_manager = VersionManager()
    storage = StorageManager(version_manager)
    quality = QualityValidator()
    schema = SchemaRegistry()
    lineage = LineageTracker()
    access = AccessControl()
    discovery = DiscoveryEngine(catalog)
    
    ingestion = IngestionManager(catalog, storage, quality, schema, lineage)
    
    return catalog, ingestion, access, discovery, lineage

def test_ingestion_and_catalog(edp_setup):
    catalog, ingestion, _, discovery, _ = edp_setup
    
    dataset = Dataset(name="user_analytics")
    dataset.metadata.tags = ["analytics", "core"]
    
    data = [{"user_id": "1", "event": "click"}, {"user_id": "2", "event": "login"}]
    
    ingestion.ingest_dataset(dataset, data, author="system")
    
    # Verify registered in catalog
    assert catalog.get_dataset(dataset.dataset_id) is not None
    
    # Verify version bumped
    assert dataset.current_version == 1
    assert len(dataset.versions) == 1
    assert dataset.versions[0].row_count == 2
    
    # Verify discovery search
    results = discovery.search_by_tag("analytics")
    assert len(results) == 1
    assert results[0].name == "user_analytics"

def test_quality_and_schema_validation(edp_setup):
    _, ingestion, _, _, _ = edp_setup
    
    dataset = Dataset(name="strict_data")
    dataset.metadata.technical_schema = {"id": "int", "value": "str"}
    
    # Invalid schema data
    bad_data = [{"id": "not_an_int", "value": "text"}]
    
    with pytest.raises(ValueError, match="Schema validation failed"):
        ingestion.ingest_dataset(dataset, bad_data, author="test")

def test_access_control(edp_setup):
    _, _, access, _, _ = edp_setup
    
    public_ds = Dataset(name="public_data")
    public_ds.metadata.classification = SecurityClassification.PUBLIC
    
    confidential_ds = Dataset(name="secret_data")
    confidential_ds.metadata.classification = SecurityClassification.CONFIDENTIAL
    
    # Anyone can read public
    assert access.check_access(public_ds, "tenant-99", AccessLevel.READ) is True
    
    # tenant-99 cannot write confidential
    assert access.check_access(confidential_ds, "tenant-99", AccessLevel.WRITE) is False
    
    # tenant isolation check
    tenant_ds = Dataset(name="t1_data", tenant_id="tenant-1")
    assert access.check_access(tenant_ds, "tenant-2", AccessLevel.READ) is False
    assert access.check_access(tenant_ds, "tenant-1", AccessLevel.READ) is True

def test_lineage_tracker(edp_setup):
    _, _, _, _, lineage = edp_setup
    
    node1 = LineageNode(node_id="api", node_type="service", name="Ingress API")
    node2 = LineageNode(node_id="raw_data", node_type="dataset", name="Raw Data")
    node3 = LineageNode(node_id="clean_data", node_type="dataset", name="Clean Data")
    
    lineage.add_node(node1)
    lineage.add_node(node2)
    lineage.add_node(node3)
    
    lineage.add_edge("api", "raw_data", "write")
    lineage.add_edge("raw_data", "clean_data", "transform")
    
    upstream = lineage.get_upstream("clean_data")
    assert len(upstream) == 1
    assert upstream[0].node_id == "raw_data"
    
    downstream = lineage.get_downstream("api")
    assert len(downstream) == 1
    assert downstream[0].node_id == "raw_data"
