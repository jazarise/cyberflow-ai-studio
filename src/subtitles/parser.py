import re

class ScriptParser:
    @staticmethod
    def parse(script_text: str) -> str:
        """
        Cleans the script text by removing markdown and extra whitespace.
        """
        # Remove bold/italic markdown
        cleaned = re.sub(r'[\*\_~`]', '', script_text)
        
        # Normalize whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        return cleaned.strip()
