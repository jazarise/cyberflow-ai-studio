from src.database.repositories.publishing import PublishingRepository

class DuplicateDetectionError(Exception):
    pass

class DatabaseValidator:
    @staticmethod
    def check_duplicate_publish(lesson_id: str, platform: str):
        records = PublishingRepository.get_by_lesson_id(lesson_id)
        for record in records:
            if record.platform == platform and record.upload_status == "success":
                raise DuplicateDetectionError(f"Lesson {lesson_id} is already successfully published to {platform}")
