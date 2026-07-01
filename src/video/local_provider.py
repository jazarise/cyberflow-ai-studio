import os
import subprocess
import logging
from .provider import VideoProvider

logger = logging.getLogger(__name__)

class LocalFFmpegProvider(VideoProvider):
    def __init__(self):
        self._jobs = {}

    def authenticate(self):
        pass

    def submit_job(self, prompt: str) -> str:
        job_id = f"ffmpeg_job_{os.urandom(4).hex()}"
        logger.info(f"Submitting local FFmpeg job {job_id} for prompt: {prompt[:50]}...")
        self._jobs[job_id] = {"prompt": prompt, "status": "DONE"}
        return job_id

    def get_job_status(self, job_id: str) -> str:
        return self._jobs.get(job_id, {}).get("status", "NOT_FOUND")

    def download_video(self, job_id: str, output_path: str) -> bool:
        job = self._jobs.get(job_id)
        if not job:
            raise ValueError(f"Job {job_id} not found.")

        prompt = job["prompt"]
        # Generate a 3-second black video with white text in the center
        # We use ffmpeg directly via subprocess
        escaped_prompt = prompt.replace("'", "").replace("\"", "")[:50] # sanitize
        
        command = [
            "ffmpeg",
            "-f", "lavfi",
            "-i", "color=c=black:s=1280x720:d=3",
            "-vf", f"drawtext=text='{escaped_prompt}':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2",
            "-c:v", "libx264",
            "-y", # overwrite
            output_path
        ]
        
        try:
            subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            logger.info(f"Local video generated at {output_path}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg generation failed: {e}")
            # Fallback to empty file if ffmpeg is not installed on system
            with open(output_path, 'wb') as f:
                f.write(b"")
            return False
