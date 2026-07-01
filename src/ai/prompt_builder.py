from pathlib import Path
from src.curriculum.models import LessonNode
from .schemas import ScriptContent

class PromptBuilder:
    def __init__(self, prompts_dir: str):
        self.prompts_dir = Path(prompts_dir)
        
    def _read_prompt(self, filename: str) -> str:
        filepath = self.prompts_dir / filename
        if not filepath.exists():
            raise FileNotFoundError(f"Prompt file not found: {filepath}")
        return filepath.read_text(encoding="utf-8")

    def build_system_prompt(self) -> str:
        return self._read_prompt("system.md")

    def build_script_prompt(self, lesson: LessonNode, brand_voice: str = "professional", audience: str = "beginners", kb_context: str = "") -> str:
        template = self._read_prompt("script.md")
        return template.replace("{{series}}", lesson.domain.value) \
                       .replace("{{title}}", lesson.title) \
                       .replace("{{category}}", lesson.domain.value) \
                       .replace("{{difficulty}}", lesson.difficulty.name) \
                       .replace("{{duration}}", "30") \
                       .replace("{{objective}}", f"Explain {lesson.title}") \
                       .replace("{{brand_voice}}", brand_voice) \
                       .replace("{{audience}}", audience) \
                       .replace("{{knowledge_base}}", kb_context)

    def build_storyboard_prompt(self, script: ScriptContent) -> str:
        template = self._read_prompt("storyboard.md")
        full_body = "\n".join(script.body)
        return template.replace("{{hook}}", script.hook) \
                       .replace("{{body}}", full_body) \
                       .replace("{{cta}}", script.cta)

    def build_metadata_prompt(self, lesson: LessonNode, script: ScriptContent) -> str:
        template = self._read_prompt("metadata.md")
        full_script = f"{script.hook}\n" + "\n".join(script.body) + f"\n{script.cta}"
        return template.replace("{{title}}", lesson.title) \
                       .replace("{{series}}", lesson.domain.value) \
                       .replace("{{script}}", full_script)
