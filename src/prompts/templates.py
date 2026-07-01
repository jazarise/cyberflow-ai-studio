import re
from typing import Dict, Any

class TemplateEngine:
    def __init__(self):
        # Matches {{variable_name}}
        self.pattern = re.compile(r'\{\{([a-zA-Z0-9_]+)\}\}')

    def extract_variables(self, template_str: str) -> list[str]:
        return list(set(self.pattern.findall(template_str)))

    def render(self, template_str: str, variables: Dict[str, Any]) -> str:
        def replacer(match):
            var_name = match.group(1)
            if var_name in variables:
                return str(variables[var_name])
            return match.group(0) # Keep original if not found
            
        return self.pattern.sub(replacer, template_str)
