from .models import KnowledgeEntry
import logging

logger = logging.getLogger(__name__)

class VersionEngine:
    @staticmethod
    def log_version(entry: KnowledgeEntry):
        """In production, this would track changes over time or maintain a history table."""
        logger.debug(f"Loaded {entry.id} (v{entry.version})")
