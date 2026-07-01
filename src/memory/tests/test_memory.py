import pytest
import time
from src.memory.models import MemoryEntry, MemoryType, Provenance, MemoryQuery, RetentionPolicy
from src.memory.memory_manager import MemoryManager
from src.memory.consolidation import ConsolidationEngine
from src.memory.forgetting import ForgettingEngine

@pytest.fixture
def memory_setup():
    manager = MemoryManager()
    consolidation = ConsolidationEngine(manager.indexer)
    forgetting = ForgettingEngine(manager.indexer)
    return manager, consolidation, forgetting

def test_memory_creation_and_retrieval(memory_setup):
    manager, _, _ = memory_setup
    
    # Create semantic memory
    mem = MemoryEntry(
        memory_type=MemoryType.SEMANTIC,
        owner_id="agent-research",
        tenant_id="tenant-1",
        content="TCP/IP is a networking protocol suite.",
        provenance=Provenance(created_by="system", source="docs")
    )
    
    manager.store_memory(mem)
    
    # Retrieve it
    query = MemoryQuery(
        tenant_id="tenant-1",
        semantic_query="How does networking work?",
        limit=1
    )
    
    results = manager.retrieve_memory(query)
    
    assert len(results) == 1
    assert results[0].memory_id == mem.memory_id
    assert results[0].embedding is not None

def test_tenant_isolation(memory_setup):
    manager, _, _ = memory_setup
    
    # Tenant 1 creates memory
    mem = MemoryEntry(
        memory_type=MemoryType.TENANT,
        owner_id="admin",
        tenant_id="tenant-1",
        content="Secret Org Data",
        provenance=Provenance(created_by="admin", source="internal")
    )
    manager.store_memory(mem)
    
    # Tenant 2 tries to read it directly by ID
    blocked = manager.get_memory_by_id(mem.memory_id, requesting_tenant_id="tenant-2")
    assert blocked is None
    
    # Tenant 2 tries to search for it
    query = MemoryQuery(
        tenant_id="tenant-2",
        semantic_query="Secret Org Data"
    )
    results = manager.retrieve_memory(query)
    assert len(results) == 0

def test_consolidation(memory_setup):
    manager, consolidation, _ = memory_setup
    
    episodes = [
        MemoryEntry(
            memory_type=MemoryType.EPISODIC,
            owner_id="agent",
            tenant_id="tenant-1",
            content="Execution 1 failed on bad input.",
            provenance=Provenance(created_by="agent", source="exec")
        )
    ]
    
    # Consolidate
    procedural = consolidation.consolidate(episodes)
    
    assert procedural.memory_type == MemoryType.PROCEDURAL
    assert procedural.tenant_id == "tenant-1"
    
    # It should now be in the store
    retrieved = manager.get_memory_by_id(procedural.memory_id, "tenant-1")
    assert retrieved is not None
    assert retrieved.memory_type == MemoryType.PROCEDURAL

def test_forgetting_engine(memory_setup):
    manager, _, forgetting = memory_setup
    
    # Create memory that expires immediately
    mem = MemoryEntry(
        memory_type=MemoryType.WORKING,
        owner_id="agent",
        tenant_id="t1",
        content="Temp string",
        provenance=Provenance(created_by="a", source="s"),
        retention=RetentionPolicy(expires_at=time.time() - 10) # Expired 10s ago
    )
    
    manager.store_memory(mem)
    
    # Ensure it's there
    assert manager.get_memory_by_id(mem.memory_id, "t1") is not None
    
    # Prune
    deleted_count = forgetting.prune()
    assert deleted_count == 1
    
    # Ensure it's gone
    assert manager.get_memory_by_id(mem.memory_id, "t1") is None
