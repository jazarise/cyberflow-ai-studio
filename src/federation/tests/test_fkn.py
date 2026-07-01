import pytest
from src.federation.models import KnowledgeSource, SourceType, FederatedQuery
from src.federation.registry import SourceRegistry
from src.federation.governance import GovernanceManager
from src.federation.planner import QueryPlanner
from src.federation.connectors import ConnectorManager
from src.federation.ranking import Ranker
from src.federation.query_engine import FederatedQueryEngine
from src.federation.graph_rag import FederatedGraphRAG

@pytest.fixture
def fkn_setup():
    registry = SourceRegistry()
    governance = GovernanceManager()
    planner = QueryPlanner(registry, governance)
    connectors = ConnectorManager()
    ranker = Ranker()
    engine = FederatedQueryEngine(planner, connectors, ranker)
    rag = FederatedGraphRAG(engine)
    
    return registry, engine, rag

def test_federated_query(fkn_setup):
    registry, engine, rag = fkn_setup
    
    source1 = KnowledgeSource(name="Internal Wiki", source_type=SourceType.INTERNAL, trust_score=0.95)
    source2 = KnowledgeSource(name="Enterprise Git", source_type=SourceType.ENTERPRISE, trust_score=0.8)
    
    registry.register(source1)
    registry.register(source2)
    
    query = FederatedQuery(tenant_id="tenant-1", prompt="System Architecture")
    
    results = engine.execute(query)
    
    assert len(results) == 2
    # Check provenance
    assert results[0].provenance.source_id in [source1.source_id, source2.source_id]
    
    # Check GraphRAG output
    answer = rag.generate_answer(query)
    assert "Synthesized Answer" in answer
    assert source1.source_id in answer
    assert source2.source_id in answer

def test_tenant_isolation(fkn_setup):
    registry, engine, _ = fkn_setup
    
    source1 = KnowledgeSource(
        name="Tenant 2 Secret Wiki", 
        source_type=SourceType.INTERNAL, 
        tenant_id="tenant-2"
    )
    registry.register(source1)
    
    # Tenant 1 tries to query
    query = FederatedQuery(tenant_id="tenant-1", prompt="Show me secrets")
    results = engine.execute(query)
    
    # Governance blocks it, 0 results returned
    assert len(results) == 0
    
    # Tenant 2 tries to query
    query2 = FederatedQuery(tenant_id="tenant-2", prompt="Show me secrets")
    results2 = engine.execute(query2)
    
    # Governance allows it
    assert len(results2) == 1

def test_trust_filtering(fkn_setup):
    registry, engine, _ = fkn_setup
    
    source1 = KnowledgeSource(name="High Trust", source_type=SourceType.INTERNAL, trust_score=0.9)
    source2 = KnowledgeSource(name="Low Trust", source_type=SourceType.EXTERNAL, trust_score=0.3)
    
    registry.register(source1)
    registry.register(source2)
    
    # Require high trust
    query = FederatedQuery(tenant_id="tenant-1", prompt="Critical data", min_trust_score=0.8)
    results = engine.execute(query)
    
    assert len(results) == 1
    assert results[0].provenance.source_id == source1.source_id
