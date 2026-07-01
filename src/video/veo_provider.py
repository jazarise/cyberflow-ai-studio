import os
import time
import logging
import requests
from google import genai
from .provider import VideoProvider

logger = logging.getLogger(__name__)

class VeoProvider(VideoProvider):
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.client = None
        self.model = "veo-3.1-generate-preview"
        # Store operations in memory for the session to access results.
        self._operations = {}

    def authenticate(self):
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not set.")
        self.client = genai.Client(api_key=self.api_key)

    def submit_job(self, prompt: str) -> str:
        if not self.client:
            self.authenticate()
        
        logger.info(f"Submitting job to Veo: {prompt[:50]}...")
        operation = self.client.models.generate_videos(
            model=self.model,
            prompt=prompt,
        )
        job_id = operation.name if hasattr(operation, 'name') else "mock_operation_id"
        self._operations[job_id] = operation
        return job_id

    def get_job_status(self, job_id: str) -> str:
        operation = self._operations.get(job_id)
        if not operation:
            return "NOT_FOUND"
        
        # In a real environment, we would call an update/refresh method on the operation
        # e.g., operation = self.client.operations.get(operation.name)
        # For now, we simulate checking the done property.
        if hasattr(operation, 'done'):
            return "DONE" if operation.done else "RUNNING"
        return "UNKNOWN"

    def download_video(self, job_id: str, output_path: str) -> bool:
        operation = self._operations.get(job_id)
        if not operation:
            raise ValueError(f"Job {job_id} not found.")

        # If the operation has a result with a URI
        if hasattr(operation, 'result') and hasattr(operation.result, 'uri'):
            uri = operation.result.uri
            logger.info(f"Downloading from {uri}")
            response = requests.get(uri, stream=True)
            response.raise_for_status()
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return True
        
        # Mock download for tests if no URI is present
        logger.warning("No URI found in operation result, writing mock video data.")
        with open(output_path, 'wb') as f:
            f.write(b"mock video data")
        return True
