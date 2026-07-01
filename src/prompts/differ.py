import difflib
from .models import PromptVersion

class PromptDiffer:
    def __init__(self):
        pass

    def generate_diff(self, old_version: PromptVersion, new_version: PromptVersion) -> str:
        if not old_version:
            return f"--- a/dev/null\n+++ b/{new_version.prompt_id}\n+ {new_version.content}"
            
        old_lines = old_version.content.splitlines()
        new_lines = new_version.content.splitlines()
        
        diff = difflib.unified_diff(
            old_lines, new_lines,
            fromfile=f"v{old_version.version}",
            tofile=f"v{new_version.version}",
            lineterm=""
        )
        return "\n".join(diff)
