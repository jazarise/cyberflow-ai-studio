from abc import ABC, abstractmethod
from .models import PublishJob

class BasePublisher(ABC):
    @abstractmethod
    def validate(self, job: PublishJob) -> bool:
        """Validates if the content and metadata meet platform requirements."""
        pass

    @abstractmethod
    def publish(self, job: PublishJob, metadata: dict) -> str:
        """Publishes the content and returns a URL or media ID."""
        pass
