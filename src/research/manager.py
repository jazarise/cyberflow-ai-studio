import logging
from typing import Dict, Any

from .collector import SourceCollector
from .analyzer import TrendAnalyzer
from .clustering import TopicClusterer
from .scorer import OpportunityScorer
from .deduplicator import DuplicateDetector
from .curriculum_mapper import CurriculumMapper
from .recommendation import ReportRecommender
from src.workflow.events import event_bus, Event, EventType
from src.workflow.jobs import JobRepository

logger = logging.getLogger(__name__)

class ResearchManager:
    def __init__(self):
        self.collector = SourceCollector()
        self.analyzer = TrendAnalyzer()
        self.clusterer = TopicClusterer()
        self.scorer = OpportunityScorer()
        self.deduplicator = DuplicateDetector()
        self.mapper = CurriculumMapper()
        self.recommender = ReportRecommender()
        self.repo = JobRepository()

    def collect_sources(self, job_id: str) -> Dict[str, Any]:
        job = self.repo.get_job(job_id)
        
        data = self.collector.collect_all()
        # Save raw data to job
        job.data["raw_sources"] = [d.model_dump() for d in data]
        self.repo.update_job_data(job_id, job.data)
        
        event_bus.emit(Event(event_type=EventType.SOURCES_COLLECTED, job_id=job_id))
        return {"_cancel_success": True}

    def analyze_trends(self, job_id: str) -> Dict[str, Any]:
        job = self.repo.get_job(job_id)
        from .models import RawSourceData
        
        raw_data = [RawSourceData(**d) for d in job.data.get("raw_sources", [])]
        topics = self.analyzer.analyze(raw_data)
        
        job.data["topics"] = [t.model_dump() for t in topics]
        self.repo.update_job_data(job_id, job.data)
        
        event_bus.emit(Event(event_type=EventType.ANALYSIS_COMPLETE, job_id=job_id))
        return {"_cancel_success": True}

    def cluster_topics(self, job_id: str) -> Dict[str, Any]:
        job = self.repo.get_job(job_id)
        from .models import TrendTopic
        
        topics = [TrendTopic(**t) for t in job.data.get("topics", [])]
        clusters = self.clusterer.cluster(topics)
        
        job.data["clusters"] = [c.model_dump() for c in clusters]
        self.repo.update_job_data(job_id, job.data)
        
        event_bus.emit(Event(event_type=EventType.TOPICS_CLUSTERED, job_id=job_id))
        return {"_cancel_success": True}

    def score_and_report(self, job_id: str) -> Dict[str, Any]:
        job = self.repo.get_job(job_id)
        from .models import TopicCluster
        
        clusters = [TopicCluster(**c) for c in job.data.get("clusters", [])]
        
        clusters = self.scorer.score(clusters)
        clusters = self.deduplicator.deduplicate(clusters)
        clusters = self.mapper.map_clusters(clusters)
        
        report = self.recommender.generate_report(job_id, clusters)
        
        job.data["report"] = report.model_dump()
        self.repo.update_job_data(job_id, job.data)
        
        event_bus.emit(Event(event_type=EventType.RESEARCH_REPORT_READY, job_id=job_id))
        return {"_cancel_success": True}
