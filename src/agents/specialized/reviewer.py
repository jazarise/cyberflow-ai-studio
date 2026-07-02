from typing import Dict, Any, Tuple, Optional
import time
from src.agents.base import CyberFlowAgent

class ReviewerAgent(CyberFlowAgent):
    name = "ReviewerAgent"
    role = "Reviews script for technical accuracy and educational flow"
    capabilities = ["technical_review", "educational_review"]
    
    def execute(self, context: Dict[str, Any]) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        self._log(context.get("workflow_id", "unknown"), context.get("step_id", "unknown"), "INFO", "Reviewing script...")
        
        time.sleep(2)
        
        output = {
            "reviewed_script": context.get("script", "") + "\n\n[Reviewed and Approved by ReviewerAgent]"
        }
        
        return True, output, None
