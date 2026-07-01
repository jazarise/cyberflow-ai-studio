from typing import Dict, List, Optional
from .models import KnowledgeSource
from .events import fkn_events, FKNEvent, FKNEventType

class SourceRegistry:
    """Central registry of federated knowledge sources."""
    
    def __init__(self):
        self._sources: Dict[str, KnowledgeSource] = {}

    def register(self, source: KnowledgeSource):
        self._sources[source.source_id] = source
        fkn_events.emit(FKNEvent(
            event_type=FKNEventType.SOURCE_REGISTERED,
            source_id=source.source_id,
            tenant_id=source.tenant_id,
            payload={"name": source.name, "type": source.source_type}
        ))

    def get_source(self, source_id: str) -> Optional[KnowledgeSource]:
        return self._sources.get(source_id)

    def list_sources(self) -> List[KnowledgeSource]:
        return list(self._sources.values())
