import re
import logging
from .models import PromptVersion, ValidationReport
from .events import prompt_events, PromptEvent, PromptEventType

logger = logging.getLogger(__name__)

class PromptValidator:
    def __init__(self):
        self.unbalanced_brace_pattern = re.compile(r'\{[^\{\}]*\}')

    def validate(self, version: PromptVersion) -> ValidationReport:
        errors = []
        warnings = []
        
        # Check basic constraints
        if not version.content.strip():
            errors.append("Prompt content cannot be empty.")
            
        # Check unbalanced braces - very basic heuristic
        # We look for single braces that aren't part of a double brace
        # A more robust regex might be needed, but this is a placeholder
        content = version.content
        # Replace valid double braces with empty string to find stray singles
        cleaned = re.sub(r'\{\{.*?\}\}', '', content)
        if '{' in cleaned or '}' in cleaned:
            errors.append("Unbalanced or invalid braces detected in template.")
            
        if not version.models:
            errors.append("At least one target model must be specified.")
            
        if len(version.content) > 100000:
            warnings.append("Prompt is very large and may exceed token limits.")

        is_valid = len(errors) == 0
        report = ValidationReport(is_valid=is_valid, errors=errors, warnings=warnings)
        
        if is_valid:
            prompt_events.emit(PromptEvent(
                event_type=PromptEventType.PROMPT_VALIDATED,
                prompt_id=version.prompt_id,
                version=version.version
            ))
        else:
            prompt_events.emit(PromptEvent(
                event_type=PromptEventType.PROMPT_VALIDATION_FAILED,
                prompt_id=version.prompt_id,
                version=version.version,
                payload={"errors": errors}
            ))
            
        return report
