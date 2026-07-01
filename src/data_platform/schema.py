from typing import Dict, Any

class SchemaRegistry:
    """Manages schema evolution and validation."""
    
    def validate_schema(self, data: Dict[str, Any], schema: Dict[str, str]) -> bool:
        """Mocks schema validation."""
        for key, expected_type in schema.items():
            if key not in data:
                return False
            # Simplified type check mock
            if expected_type == "int" and not isinstance(data[key], int):
                return False
            if expected_type == "str" and not isinstance(data[key], str):
                return False
        return True
