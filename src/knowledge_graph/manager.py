import logging
from .graph import KnowledgeGraphStore
from .ontology import OntologyRegistry
from .ingestion import IngestionPipeline
from .reasoning import GraphReasoningEngine
from .graphrag import GraphRAGEngine

logger = logging.getLogger(__name__)

class KnowledgeGraphManager:
    """Facade orchestrating the Enterprise Knowledge Graph."""
    
    def __init__(self):
        self.graph = KnowledgeGraphStore()
        self.ontology = OntologyRegistry()
        self.ingestion = IngestionPipeline(self.graph, self.ontology)
        self.reasoning = GraphReasoningEngine(self.graph)
        self.graphrag = GraphRAGEngine(self.graph)
        
    # Provides a unified API for the rest of CyberFlow to interact with the KG.
