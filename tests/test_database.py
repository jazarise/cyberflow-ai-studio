import pytest
import os
from src.database.config import config
from src.database.engine import DatabaseEngine
from src.database.repositories import LessonsRepository, JobsRepository, PublishingRepository, AnalyticsRepository
from src.database.models import LessonModel, JobModel, PublishingHistoryModel
from src.database.backup import DatabaseBackup
from src.database.validator import DatabaseValidator, DuplicateDetectionError

@pytest.fixture
def test_db(tmp_path):
    db_file = tmp_path / "test_cyberflow.db"
    backup_dir = tmp_path / "backups"
    
    # Override config for tests
    config.db_path = str(db_file)
    config.backup_dir = str(backup_dir)
    
    engine = DatabaseEngine(str(db_file))
    engine.initialize()
    
    return str(db_file)

def test_migrations_and_repositories(test_db):
    # Insert Lesson
    lesson = LessonModel(lesson_id="L1", topic="Test", category="Tech", status="PENDING")
    LessonsRepository.create(lesson)
    
    fetched = LessonsRepository.get("L1")
    assert fetched.topic == "Test"
    
    # Insert Job
    job = JobModel(job_id="J1", lesson_id="L1", current_state="PROCESSING")
    JobsRepository.create(job)
    
    fetched_job = JobsRepository.get("J1")
    assert fetched_job.current_state == "PROCESSING"

def test_analytics_and_publishing(test_db):
    # Insert Publishing History
    pub1 = PublishingHistoryModel(lesson_id="L1", platform="youtube", upload_status="success")
    pub2 = PublishingHistoryModel(lesson_id="L2", platform="instagram", upload_status="failed")
    
    PublishingRepository.create(pub1)
    PublishingRepository.create(pub2)
    
    metrics = AnalyticsRepository.get_metrics()
    assert metrics.total_published == 1
    assert metrics.success_rate == 50.0
    assert metrics.failure_counts.get("failed") == 1

def test_duplicate_detection(test_db):
    pub = PublishingHistoryModel(lesson_id="L3", platform="youtube", upload_status="success")
    PublishingRepository.create(pub)
    
    with pytest.raises(DuplicateDetectionError):
        DatabaseValidator.check_duplicate_publish("L3", "youtube")
        
def test_backup_creation(test_db):
    backup_file = DatabaseBackup.create_backup()
    assert os.path.exists(backup_file)
