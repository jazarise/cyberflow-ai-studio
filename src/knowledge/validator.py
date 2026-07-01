from typing import Dict, Any

class ValidationException(Exception):
    pass

class KnowledgeValidator:
    @staticmethod
    def validate_raw_data(data: Dict[str, Any], filepath: str) -> bool:
        required_fields = ["id", "topic", "definition"]
        for field in required_fields:
            if field not in data:
                raise ValidationException(f"Missing required field '{field}' in {filepath}")
        return True
