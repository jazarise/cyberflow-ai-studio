from typing import List
from .models import FederatedQuery, KnowledgeResult, ProvenanceRecord
from .registry import KnowledgeSource

class BaseConnector:
    """Abstract connector to a knowledge source."""
    def query(self, source: KnowledgeSource, query: FederatedQuery) -> List[KnowledgeResult]:
        raise NotImplementedError

class MockConnector(BaseConnector):
    """Mocks execution against an external or internal source."""
    
    def query(self, source: KnowledgeSource, query: FederatedQuery) -> List[KnowledgeResult]:
        # Return a mocked result representing the source's answer
        prov = ProvenanceRecord(source_id=source.source_id, confidence=0.9)
        return [
            KnowledgeResult(
                content=f"Result from {source.name} answering: {query.prompt}",
                provenance=prov,
                score=0.85
            )
        ]

class ConnectorManager:
    """Manages dispatching queries to the appropriate connectors."""
    def __init__(self):
        self.mock_connector = MockConnector()
        
    def get_connector(self, source: KnowledgeSource) -> BaseConnector:
        return self.mock_connector
