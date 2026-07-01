import logging
from .registry import AgentRegistry
from .planner import PlannerAgent
from .coordinator import AgentCoordinator
from .memory import SharedMemoryManager
from .tools import ToolExecutionEngine
from .safety import SafetyEnforcer

logger = logging.getLogger(__name__)

class MultiAgentManager:
    """Top-level facade for the Enterprise Multi-Agent Framework."""
    
    def __init__(self):
        self.registry = AgentRegistry()
        self.planner = PlannerAgent()
        self.coordinator = AgentCoordinator(self.registry)
        self.memory = SharedMemoryManager()
        self.tools = ToolExecutionEngine()
        self.safety = SafetyEnforcer()
        
    def run_goal(self, goal: str) -> bool:
        """End-to-end multi-agent workflow."""
        logger.info(f"Multi-Agent Manager initiating goal: {goal}")
        
        # 1. Plan
        tasks = self.planner.decompose_goal(goal)
        
        # 2. Execute
        success = self.coordinator.execute_plan(tasks)
        
        return success
