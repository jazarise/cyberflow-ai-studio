import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.curriculum.models import LessonNode
from .client import GeminiClient
from .prompt_builder import PromptBuilder
from .validator import ContentValidator, ValidationError
from .schemas import ContentPackage, ScriptContent, StoryboardContent, MetadataContent

logger = logging.getLogger(__name__)

class AIGenerator:
    def __init__(self, prompts_dir: str, output_dir: str, api_key: Optional[str] = None):
        self.client = GeminiClient(api_key=api_key)
        self.prompt_builder = PromptBuilder(prompts_dir)
        self.validator = ContentValidator()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_content_package(self, lesson: LessonNode, brand_voice: str = "professional", audience: str = "beginners", kb_context: str = "") -> ContentPackage:
        """
        Orchestrates the multi-stage generation pipeline for a lesson.
        """
        system_prompt = self.prompt_builder.build_system_prompt()
        
        logger.info(f"Starting generation for lesson {lesson.lesson_id}: {lesson.title}")

        try:
            # Stage 1: Script
            logger.info("Generating Script...")
            script_prompt = self.prompt_builder.build_script_prompt(
                lesson, brand_voice=brand_voice, audience=audience, kb_context=kb_context
            )
            script_content = self.client.generate_structured_output(
                script_prompt, ScriptContent, system_prompt
            )

            # Stage 2: Storyboard
            logger.info("Generating Storyboard...")
            storyboard_prompt = self.prompt_builder.build_storyboard_prompt(script_content)
            storyboard_content = self.client.generate_structured_output(
                storyboard_prompt, StoryboardContent, system_prompt
            )

            # Stage 3: Metadata
            logger.info("Generating Metadata...")
            metadata_prompt = self.prompt_builder.build_metadata_prompt(lesson, script_content)
            metadata_content = self.client.generate_structured_output(
                metadata_prompt, MetadataContent, system_prompt
            )

            # Stage 4: Assembly and Validation
            package = ContentPackage(
                lesson_id=lesson.lesson_id,
                script=script_content,
                storyboard=storyboard_content,
                metadata=metadata_content
            )
            
            logger.info("Validating generated package...")
            self.validator.validate(package, lesson)
            
            self._save_package(package)
            logger.info(f"Package for lesson {lesson.lesson_id} saved successfully.")
            return package

        except Exception as e:
            logger.error(f"Generation failed for lesson {lesson.lesson_id}: {e}")
            raise

    def _save_package(self, package: ContentPackage):
        filename = f"lesson_{package.lesson_id}_package.json"
        filepath = self.output_dir / filename
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(package.model_dump_json(indent=2))
