import os
from typing import Type
from pydantic import BaseModel, Field
from src.ai.client import GeminiClient
from src.ai.schemas import ScriptContent
from src.quality.models import ValidationCategory, ValidationResult

class ValidatorResponse(BaseModel):
    score: int = Field(..., ge=0, le=100)
    feedback: str = Field(...)

class BaseValidator:
    category: ValidationCategory
    system_prompt: str
    
    def __init__(self, api_key: str = None):
        self.client = GeminiClient(api_key=api_key or os.getenv("GEMINI_API_KEY", "dummy"))
        
    def validate(self, script: ScriptContent) -> ValidationResult:
        prompt = f"""
        Evaluate the following script for {self.category.value}.
        Title: {script.title}
        Hook: {script.hook}
        Body: {' '.join(script.body)}
        CTA: {script.cta}
        
        Provide a score from 0-100 and constructive feedback on how to improve.
        """
        response = self.client.generate_structured_output(
            prompt=prompt,
            schema=ValidatorResponse,
            system_prompt=self.system_prompt
        )
        return ValidationResult(
            category=self.category,
            score=response.score,
            feedback=response.feedback
        )

class TechnicalValidator(BaseValidator):
    category = ValidationCategory.TECHNICAL
    system_prompt = "You are a senior technical reviewer. Verify facts, commands, terminology, ports, and protocols for accuracy. Reject misleading information."

class EducationalValidator(BaseValidator):
    category = ValidationCategory.EDUCATIONAL
    system_prompt = "You are a senior instructional designer. Ensure the script is beginner-friendly, builds concepts logically, and avoids unnecessary jargon."

class EngagementValidator(BaseValidator):
    category = ValidationCategory.ENGAGEMENT
    system_prompt = "You are an expert content strategist. Score the hook strength, viewer retention tactics, curiosity loops, and overall watchability."

class BrandValidator(BaseValidator):
    category = ValidationCategory.BRAND
    system_prompt = "You are a brand guardian. Ensure the script matches the brand voice, uses consistent terminology, and fits the creator's educational style."

class PlatformValidator(BaseValidator):
    category = ValidationCategory.PLATFORM
    system_prompt = "You are a platform compliance expert. Ensure the content meets YouTube Shorts and Instagram Reels guidelines, uses safe language, and has no policy violations."
