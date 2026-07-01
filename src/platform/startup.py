from typing import List, Callable
import logging

logger = logging.getLogger(__name__)

class StartupSequence:
    """Executes initialization hooks in dependency order."""
    
    def __init__(self):
        self.hooks: List[Callable] = []
        
    def add_step(self, func: Callable):
        self.hooks.append(func)
        
    def execute(self) -> bool:
        for step in self.hooks:
            try:
                step()
            except Exception as e:
                logger.error(f"Startup step failed: {e}")
                return False
        return True
