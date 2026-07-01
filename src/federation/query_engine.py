import asyncio
from typing import List
from .models import FederatedQuery, KnowledgeResult
from .planner import QueryPlanner
from .connectors import ConnectorManager
from .ranking import Ranker
from .events import fkn_events, FKNEvent, FKNEventType

class FederatedQueryEngine:
    """Executes distributed queries across knowledge sources."""
    
    def __init__(self, planner: QueryPlanner, connectors: ConnectorManager, ranker: Ranker):
        self.planner = planner
        self.connectors = connectors
        self.ranker = ranker

    def execute(self, query: FederatedQuery) -> List[KnowledgeResult]:
        """Executes a federated query. (Mocked async)"""
        sources = self.planner.plan(query)
        all_results = []
        
        # In production this would be asyncio.gather
        for source in sources:
            connector = self.connectors.get_connector(source)
            try:
                results = connector.query(source, query)
                all_results.extend(results)
            except Exception:
                fkn_events.emit(FKNEvent(
                    event_type=FKNEventType.SOURCE_UNAVAILABLE,
                    source_id=source.source_id,
                    query_id=query.query_id
                ))

        ranked_results = self.ranker.rank(all_results)
        
        fkn_events.emit(FKNEvent(
            event_type=FKNEventType.FEDERATED_QUERY_EXECUTED,
            tenant_id=query.tenant_id,
            query_id=query.query_id,
            payload={"sources_queried": len(sources), "results_returned": len(ranked_results)}
        ))
        
        return ranked_results
