from typing import List
from .models import KnowledgeEntry
from .search import SearchEngine
from src.curriculum.models import LessonNode

class RetrievalEngine:
    def __init__(self, search_engine: SearchEngine, max_results: int):
        self.search_engine = search_engine
        self.max_results = max_results
        
    def get_context_for_lesson(self, lesson: LessonNode) -> List[KnowledgeEntry]:
        # Construct query from the lesson's metadata
        query_tags = list(lesson.tags)
        query_tags.append(lesson.domain.value)
        query_tags.extend(lesson.title.split())
        
        search_results = self.search_engine.search(query_tags, top_k=self.max_results)
        return [r.entry for r in search_results]
        
    def format_context_for_prompt(self, entries: List[KnowledgeEntry]) -> str:
        if not entries:
            return ""
            
        context = "### KNOWLEDGE BASE CONTEXT ###\nUse the following curated facts to ground your script:\n\n"
        for i, entry in enumerate(entries):
            context += f"--- Concept {i+1}: {entry.topic} ---\n"
            context += f"Definition: {entry.definition}\n"
            if entry.key_terms:
                context += f"Key Terms: {', '.join(entry.key_terms)}\n"
            if entry.misconceptions:
                context += "Misconceptions to Address:\n"
                for m in entry.misconceptions:
                    context += f"  - {m}\n"
            if entry.suggested_visuals:
                context += "Visual Ideas:\n"
                for v in entry.suggested_visuals:
                    context += f"  - {v}\n"
            context += "\n"
        return context
