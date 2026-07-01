import logging
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)

class OntologyRegistry:
    """Defines valid entity types and their allowed relationships."""
    
    def __init__(self):
        self.valid_entity_types = {"CVE", "Product", "Technique", "Control", "Threat Actor", "Lesson", "Topic"}
        
        # Format: (SourceType, RelType, TargetType)
        self.valid_relationships = {
            ("CVE", "affects", "Product"),
            ("Technique", "mitigated_by", "Control"),
            ("Lesson", "teaches", "Topic"),
            ("Threat Actor", "uses", "Technique")
        }
        
    def validate_entity(self, entity_type: str) -> bool:
        return entity_type in self.valid_entity_types
        
    def validate_relationship(self, source_type: str, rel_type: str, target_type: str) -> bool:
        return (source_type, rel_type, target_type) in self.valid_relationships
