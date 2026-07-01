import pytest
from src.knowledge.models import KnowledgeEntry
from src.knowledge.indexing import IndexingEngine
from src.knowledge.search import SearchEngine
from src.knowledge.retrieval import RetrievalEngine
from src.curriculum.models import LessonNode, Domain, Difficulty

@pytest.fixture
def sample_entries():
    return [
        KnowledgeEntry(
            id="1", topic="DHCP Basics", tags=["networking", "dhcp"], 
            definition="Assigns IP."
        ),
        KnowledgeEntry(
            id="2", topic="DNS Basics", tags=["networking", "dns"], 
            definition="Resolves names."
        )
    ]

def test_indexing_and_search(sample_entries):
    index = IndexingEngine()
    index.build_index(sample_entries)
    
    assert "dhcp" in index.inverted_index
    assert "dns" in index.inverted_index
    assert "networking" in index.inverted_index
    assert len(index.inverted_index["networking"]) == 2
    
    search = SearchEngine(index)
    results = search.search(["dhcp", "networking"])
    
    assert len(results) == 2
    # DHCP should score higher because it matches both tags
    assert results[0].entry.id == "1"
    assert results[0].score > results[1].score

def test_retrieval_formatting(sample_entries):
    index = IndexingEngine()
    index.build_index(sample_entries)
    search = SearchEngine(index)
    retrieval = RetrievalEngine(search, max_results=1)
    
    lesson = LessonNode(
        lesson_id="L1", title="Understanding DHCP", domain=Domain.NETWORKING,
        difficulty=Difficulty.BEGINNER, tags=["dhcp"]
    )
    
    entries = retrieval.get_context_for_lesson(lesson)
    assert len(entries) == 1
    assert entries[0].id == "1"
    
    formatted = retrieval.format_context_for_prompt(entries)
    assert "### KNOWLEDGE BASE CONTEXT ###" in formatted
    assert "Assigns IP" in formatted
