from .models import ProvenanceRecord

class ProvenanceTracker:
    """Tracks origin and author of knowledge chunks."""
    
    def attach_provenance(self, source_id: str, author: str = "system") -> ProvenanceRecord:
        return ProvenanceRecord(source_id=source_id, author=author)
