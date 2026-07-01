import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class WorkflowDebugger:
    """State tracking for pausing and stepping through visual workflows."""
    
    def __init__(self):
        self.breakpoints = set()
        
    def add_breakpoint(self, node_id: str):
        self.breakpoints.add(node_id)
        logger.info(f"Breakpoint added at node {node_id}")
        
    def check_breakpoint(self, node_id: str) -> bool:
        if node_id in self.breakpoints:
            logger.warning(f"Execution paused at breakpoint: {node_id}")
            return True
        return False
