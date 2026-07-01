from typing import List
from .models import FederatedQuery, KnowledgeSource
from .registry import SourceRegistry
from .governance import GovernanceManager

class QueryPlanner:
    """Decides which sources to hit based on query requirements."""
    
    def __init__(self, registry: SourceRegistry, governance: GovernanceManager):
        self.registry = registry
        self.governance = governance
        
    def plan(self, query: FederatedQuery) -> List[KnowledgeSource]:
        sources_to_query = []
        all_sources = self.registry.list_sources()
        
        for source in all_sources:
            # 1. Tenant Check
            if not self.governance.can_query(source, query.tenant_id):
                continue
                
            # 2. Trust Check
            if source.trust_score < query.min_trust_score:
                continue
                
            # 3. Target filtering
            if query.target_sources and source.source_id not in query.target_sources:
                continue
                
            sources_to_query.append(source)
            
        return sources_to_query
