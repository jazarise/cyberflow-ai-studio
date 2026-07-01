from .models import SourceType

class TrustManager:
    """Manages trust scores for federated sources."""
    
    def get_default_trust(self, source_type: SourceType) -> float:
        if source_type == SourceType.INTERNAL:
            return 0.95
        elif source_type == SourceType.ENTERPRISE:
            return 0.80
        elif source_type == SourceType.EXTERNAL:
            return 0.40
        return 0.5
