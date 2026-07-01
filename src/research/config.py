import yaml
import logging
from typing import List
from .models import ResearchSource
import os

logger = logging.getLogger(__name__)

class ResearchConfig:
    @staticmethod
    def load_sources(file_path: str = "data/research_sources.yaml") -> List[ResearchSource]:
        sources = []
        if not os.path.exists(file_path):
            logger.warning(f"Research sources config not found at {file_path}")
            return sources
            
        try:
            with open(file_path, 'r') as f:
                data = yaml.safe_load(f) or {}
                for src in data.get("sources", []):
                    sources.append(ResearchSource(**src))
        except Exception as e:
            logger.error(f"Failed to load research sources: {e}")
            
        return sources
