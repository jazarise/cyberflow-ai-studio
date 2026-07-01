import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class Downloader:
    @staticmethod
    def ensure_directory(output_dir: str):
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
    @staticmethod
    def get_scene_filepath(output_dir: str, lesson_id: int, scene_index: int) -> str:
        return str(Path(output_dir) / f"lesson_{lesson_id}_scene_{scene_index}.mp4")

    @staticmethod
    def get_final_filepath(output_dir: str, lesson_id: int) -> str:
        return str(Path(output_dir) / f"lesson_{lesson_id}.mp4")
