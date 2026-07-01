from abc import ABC, abstractmethod
from typing import Optional

class VideoProvider(ABC):
    @abstractmethod
    def authenticate(self):
        """Authenticate with the provider."""
        pass

    @abstractmethod
    def submit_job(self, prompt: str) -> str:
        """Submit a video generation job and return a job/operation ID."""
        pass

    @abstractmethod
    def get_job_status(self, job_id: str) -> str:
        """Get the current status of the job."""
        pass

    @abstractmethod
    def download_video(self, job_id: str, output_path: str) -> bool:
        """Download the completed video to the specified path."""
        pass
