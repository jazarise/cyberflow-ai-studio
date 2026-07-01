import logging
from src.workflow.jobs import JobRepository
from src.analytics.storage import AnalyticsRepository
from src.learning.engine import LearningEngine

logger = logging.getLogger(__name__)

class LearningManager:
    @staticmethod
    def process(job_id: str) -> bool:
        logger.info(f"Starting learning engine for job {job_id}")
        
        repo = JobRepository()
        job = repo.get_job(job_id)
        if not job:
            logger.error(f"Job {job_id} not found for learning.")
            return False
            
        analytics_repo = AnalyticsRepository()
        
        # 1. Fetch recent historical data (for this job + others) to see trends
        all_metrics = analytics_repo.get_all_metrics()
        
        # 2. Invoke Learning Engine
        engine = LearningEngine()
        try:
            recs = engine.generate_recommendations(all_metrics)
        except Exception as e:
            logger.error(f"LearningEngine failed: {e}")
            return False
            
        # 3. Save recommendations locally
        for rec in recs:
            # rec is LearningRecommendation from models.py
            # we need to extract category, instruction, confidence
            category = rec.category.value if hasattr(rec, 'category') else "General"
            instruction = rec.rule.instruction if hasattr(rec, 'rule') else "Unknown"
            confidence = rec.confidence if hasattr(rec, 'confidence') else 0.8
            analytics_repo.save_recommendation(job_id, category, instruction, confidence)
            
        # 4. We can optionally auto-approve high confidence ones
        high_conf_recs = [r for r in recs if getattr(r, 'confidence', 0) > 0.9]
        if high_conf_recs:
            engine.approve_recommendations(high_conf_recs)
            logger.info(f"Auto-approved {len(high_conf_recs)} recommendations.")
            
        logger.info(f"Generated {len(recs)} recommendations for job {job_id}")
        return True
