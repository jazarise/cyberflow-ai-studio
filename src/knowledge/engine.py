import logging
from typing import Optional
from .config import KnowledgeConfig
from .ingestion import IngestionEngine
from .indexing import IndexingEngine
from .search import SearchEngine
from .retrieval import RetrievalEngine
from src.curriculum.models import LessonNode

logger = logging.getLogger(__name__)

class KnowledgeEngine:
    def __init__(self, config: Optional[KnowledgeConfig] = None):
        self.config = config or KnowledgeConfig()
        
        # Build pipeline
        self.ingestion = IngestionEngine(self.config)
        self.index = IndexingEngine()
        self.search = SearchEngine(self.index)
        self.retrieval = RetrievalEngine(self.search, self.config.max_retrieval_results)
        
        # Initialize
        self.refresh_index()
        
    def refresh_index(self):
        logger.info("Refreshing knowledge base index...")
        entries = self.ingestion.load_all()
        self.index.build_index(entries)
        
    def get_prompt_context(self, lesson: LessonNode) -> str:
        entries = self.retrieval.get_context_for_lesson(lesson)
        if not entries:
            logger.debug(f"No knowledge base context found for {lesson.lesson_id}")
            return ""
            
        logger.info(f"Retrieved {len(entries)} knowledge entries for {lesson.lesson_id}")
        return self.retrieval.format_context_for_prompt(entries)
