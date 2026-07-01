from .events import fkn_events, FKNEvent, FKNEventType

class SemanticLinker:
    """Identifies and stores semantic links between separate sources."""
    def create_link(self, source_a: str, source_b: str, relation: str):
        fkn_events.emit(FKNEvent(
            event_type=FKNEventType.LINK_CREATED,
            payload={"source_a": source_a, "source_b": source_b, "relation": relation}
        ))
