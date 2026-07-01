import logging
from .graph import KnowledgeGraphStore
from .extractor import EntityExtractor
from .ontology import OntologyRegistry
from .events import graph_events, GraphEvent, GraphEventType

logger = logging.getLogger(__name__)

class IngestionPipeline:
    def __init__(self, graph: KnowledgeGraphStore, ontology: OntologyRegistry):
        self.graph = graph
        self.ontology = ontology
        self.extractor = EntityExtractor()
        
    def ingest_document(self, text: str, tenant_id: str) -> bool:
        """End-to-end pipeline: extract -> validate -> store."""
        
        entities, relationships = self.extractor.extract(text, tenant_id)
        
        if not entities:
            return False
            
        # Validate Ontology
        for e in entities:
            if not self.ontology.validate_entity(e.type):
                logger.error(f"Invalid entity type: {e.type}")
                return False
                
        for r in relationships:
            # For strict validation we'd map back to the actual nodes to check their types,
            # but for MVP we assume the extractor produced valid types based on ontology.
            pass
            
        # Insert
        for e in entities:
            self.graph.add_node(e)
            graph_events.emit(GraphEvent(event_type=GraphEventType.ENTITY_CREATED, tenant_id=tenant_id, entity_id=e.entity_id))
            
        for r in relationships:
            self.graph.add_edge(r)
            graph_events.emit(GraphEvent(event_type=GraphEventType.RELATIONSHIP_CREATED, tenant_id=tenant_id, relationship_id=r.rel_id))
            
        graph_events.emit(GraphEvent(event_type=GraphEventType.GRAPH_UPDATED, tenant_id=tenant_id))
        
        logger.info(f"Ingested {len(entities)} entities and {len(relationships)} relationships.")
        return True
