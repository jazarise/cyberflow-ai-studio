import json
from pathlib import Path
from typing import Optional
from .models import Curriculum

class CurriculumLoader:
    def __init__(self, curriculum_dir: str):
        self.curriculum_dir = Path(curriculum_dir)
        
    def load(self, filename: str) -> Curriculum:
        """Loads a curriculum JSON file and parses it into a Curriculum model."""
        filepath = self.curriculum_dir / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Curriculum file not found: {filepath}")
            
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        return Curriculum(**data)
