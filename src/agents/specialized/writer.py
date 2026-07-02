from typing import Dict, Any, Tuple, Optional
import time
from src.agents.base import CyberFlowAgent

class WriterAgent(CyberFlowAgent):
    name = "WriterAgent"
    role = "Transforms research into an engaging educational script"
    capabilities = ["script_generation", "storytelling", "hooks"]
    
    def execute(self, context: Dict[str, Any]) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        self._log(context.get("workflow_id", "unknown"), context.get("step_id", "unknown"), "INFO", "Writing script based on research...")
        
        time.sleep(2)
        
        output = {
            "script": "Welcome to CyberFlow! Today we are learning about " + context.get("topic", "Unknown") + ". Let's dive in!"
        }
        
        return True, output, None
