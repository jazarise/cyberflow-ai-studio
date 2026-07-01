from typing import List, Dict, Set
from .models import KnowledgeEntry

class IndexingEngine:
    def __init__(self):
        # Maps a tag/keyword to a set of entry IDs
        self.inverted_index: Dict[str, Set[str]] = {}
        # Stores the actual entries
        self.document_store: Dict[str, KnowledgeEntry] = {}

    def build_index(self, entries: List[KnowledgeEntry]):
        self.inverted_index.clear()
        self.document_store.clear()
        
        for entry in entries:
            self.document_store[entry.id] = entry
            
            # Index by tags
            for tag in entry.tags:
                tag_lower = tag.lower()
                if tag_lower not in self.inverted_index:
                    self.inverted_index[tag_lower] = set()
                self.inverted_index[tag_lower].add(entry.id)
                
            # Naive token indexing of the topic
            words = entry.topic.lower().split()
            for word in words:
                clean_word = "".join(c for c in word if c.isalnum())
                if clean_word:
                    if clean_word not in self.inverted_index:
                        self.inverted_index[clean_word] = set()
                    self.inverted_index[clean_word].add(entry.id)
