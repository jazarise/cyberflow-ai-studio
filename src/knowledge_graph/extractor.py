import logging
import uuid
from typing import List, Tuple
from .models import Entity, Relationship

logger = logging.getLogger(__name__)

class EntityExtractor:
    """Simulates NLP parsing of unstructured text into a graph schema."""
    
    def extract(self, text: str, tenant_id: str) -> Tuple[List[Entity], List[Relationship]]:
        logger.info(f"Extracting entities from text...")
        
        # Deterministic mock based on keywords
        entities = []
        relationships = []
        
        if "CVE-2024" in text and "Windows" in text:
            e1 = Entity(entity_id=f"e_{uuid.uuid4().hex[:6]}", type="CVE", name="CVE-2024-1234", tenant_id=tenant_id)
            e2 = Entity(entity_id=f"e_{uuid.uuid4().hex[:6]}", type="Product", name="Windows 11", tenant_id=tenant_id)
            rel = Relationship(
                rel_id=f"r_{uuid.uuid4().hex[:6]}", 
                source_id=e1.entity_id, 
                target_id=e2.entity_id, 
                type="affects", 
                tenant_id=tenant_id
            )
            entities.extend([e1, e2])
            relationships.append(rel)
            
        return entities, relationships
