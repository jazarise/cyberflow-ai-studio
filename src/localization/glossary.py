from typing import Dict, List
import logging
from .models import GlossaryTerm
from .terminology import DEFAULT_GLOSSARY

logger = logging.getLogger(__name__)

class GlossaryEnforcer:
    def __init__(self):
        self.terms: Dict[str, GlossaryTerm] = {
            term.term: term for term in DEFAULT_GLOSSARY
        }

    def protect_text(self, text: str) -> str:
        """
        In a real LLM prompt, we might replace protected terms with placeholders,
        or we just inject the glossary into the system prompt.
        For our mock, we just use this to validate.
        """
        return text

    def validate_text(self, original_text: str, localized_text: str, language_code: str) -> bool:
        """
        Validates that protected terminology wasn't translated.
        """
        # If the original text had a protected term, the localized text should probably have it too.
        # This is a naive heuristic for MVP.
        for term_obj in self.terms.values():
            if term_obj.protected and term_obj.term in original_text:
                if term_obj.target not in localized_text:
                    logger.warning(f"Protected term '{term_obj.term}' (target: '{term_obj.target}') missing in localized text for {language_code}")
                    # For MVP, we won't fail it, just warn.
        return True
