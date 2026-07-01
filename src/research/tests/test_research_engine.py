import pytest
from src.research.models import RawSourceData, TrendTopic, TopicCluster
from src.research.analyzer import TrendAnalyzer
from src.research.clustering import TopicClusterer
from src.research.scorer import OpportunityScorer
from src.research.deduplicator import DuplicateDetector

def test_trend_analyzer():
    analyzer = TrendAnalyzer()
    raw_data = [
        RawSourceData(source_name="NVD", content="Passkeys are critical now", url="example.com/1"),
        RawSourceData(source_name="GitHub", content="New FIDO2 library released", url="example.com/2"),
        RawSourceData(source_name="Blog", content="Irrelevant post about a dog", url="example.com/3")
    ]
    
    topics = analyzer.analyze(raw_data)
    
    assert len(topics) == 1
    assert "Passkeys" in topics[0].name
    assert len(topics[0].source_references) == 2 # Merged both sources

def test_topic_clusterer():
    clusterer = TopicClusterer()
    topics = [
        TrendTopic(name="Passkeys", growth_score=90, education_score=90, difficulty="Easy", summary=""),
        TrendTopic(name="Zero Trust Architecture", growth_score=80, education_score=70, difficulty="Hard", summary="")
    ]
    
    clusters = clusterer.cluster(topics)
    assert len(clusters) == 2
    assert any("Authentication" in c.cluster_name for c in clusters)
    assert any("General Security" in c.cluster_name for c in clusters)

def test_opportunity_scorer():
    scorer = OpportunityScorer()
    
    auth_topics = [
        TrendTopic(name="Passkeys", growth_score=95, education_score=95, difficulty="Easy", summary=""),
    ]
    gen_topics = [
        TrendTopic(name="Obscure Protocol", growth_score=20, education_score=30, difficulty="Hard", summary=""),
    ]
    
    clusters = [
        TopicCluster(cluster_name="Auth", topics=auth_topics),
        TopicCluster(cluster_name="Obscure", topics=gen_topics)
    ]
    
    scored_clusters = scorer.score(clusters)
    
    assert scored_clusters[0].cluster_name == "Auth"
    assert scored_clusters[0].priority == "High"
    
    assert scored_clusters[1].cluster_name == "Obscure"
    assert scored_clusters[1].priority == "Low"

def test_duplicate_detector():
    deduplicator = DuplicateDetector()
    clusters = [
        TopicCluster(cluster_name="DHCP Overview", topics=[]),
        TopicCluster(cluster_name="Passkeys", topics=[])
    ]
    
    result = deduplicator.deduplicate(clusters)
    
    assert result[0].is_duplicate is True  # DHCP is in mock published list
    assert result[1].is_duplicate is False # Passkeys is not
