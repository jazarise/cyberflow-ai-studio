import logging
from typing import List
from .models import RawSourceData, TrendTopic

logger = logging.getLogger(__name__)

class TrendAnalyzer:
    def __init__(self):
        pass

    def analyze(self, data: List[RawSourceData]) -> List[TrendTopic]:
        logger.info(f"Analyzing {len(data)} raw sources for trends")
        
        # Mocking LLM extraction of entities and trends
        topics = []
        for item in data:
            if "Passkeys" in item.content or "FIDO2" in item.content:
                topics.append(
                    TrendTopic(
                        name="Passkeys & Passwordless",
                        growth_score=90,
                        education_score=95,
                        difficulty="Intermediate",
                        summary="The industry is shifting towards passwordless authentication.",
                        source_references=[item.url] if item.url else []
                    )
                )
                
        # Deduplicate naive exact matches from extraction
        unique_topics = {}
        for t in topics:
            if t.name not in unique_topics:
                unique_topics[t.name] = t
            else:
                unique_topics[t.name].source_references.extend(t.source_references)
                
        logger.info(f"Extracted {len(unique_topics)} unique trend topics")
        return list(unique_topics.values())
