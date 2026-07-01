from typing import Dict, Any, List
from .models import ThumbnailConcept
import logging

logger = logging.getLogger(__name__)

class ThumbnailPlanner:
    def __init__(self):
        pass

    def plan(self, script: Dict[str, Any]) -> List[ThumbnailConcept]:
        """
        Analyzes the script and generates multiple thumbnail concepts.
        In a full implementation, this might call an LLM. For MVP, we extract keywords.
        """
        title = script.get("title", "Awesome Video")
        hook = script.get("hook", "")
        keywords = script.get("keywords", [])
        
        if not keywords:
            words = set((title + " " + hook).split())
            keywords = [w for w in words if len(w) > 4][:3]
            
        if not keywords:
            keywords = ["Tech", "Tutorial"]

        # Generate a few concepts
        concepts = [
            ThumbnailConcept(
                topic=title,
                emotion="Curiosity",
                headline=f"How {keywords[0]} Works" if keywords else title,
                keywords=keywords
            ),
            ThumbnailConcept(
                topic=title,
                emotion="Excitement",
                headline=f"Master {keywords[0]}" if keywords else f"Master {title}",
                keywords=keywords[:2]
            )
        ]
        
        logger.info(f"Planned {len(concepts)} thumbnail concepts.")
        return concepts
