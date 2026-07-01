import logging
import uuid
from typing import List
from .models import AgentTask
from .events import agent_events, AgentEvent, AgentEventType

logger = logging.getLogger(__name__)

class PlannerAgent:
    """Breaks down a high-level goal into executable AgentTasks."""
    
    def decompose_goal(self, goal: str) -> List[AgentTask]:
        logger.info(f"Planner Agent decomposing goal: {goal}")
        
        # Mock LLM generation. In reality, this calls an LLM to generate a JSON array of tasks.
        tasks = []
        if "DNS" in goal:
            tasks = [
                AgentTask(task_id=f"t_{uuid.uuid4().hex[:8]}", goal="Research DNS architecture", required_capabilities=["research"]),
                AgentTask(task_id=f"t_{uuid.uuid4().hex[:8]}", goal="Write DNS lesson script", required_capabilities=["scripting"])
            ]
        else:
            tasks = [
                AgentTask(task_id=f"t_{uuid.uuid4().hex[:8]}", goal="Analyze generic request", required_capabilities=["research"])
            ]
            
        logger.info(f"Decomposed into {len(tasks)} tasks.")
        
        agent_events.emit(AgentEvent(
            event_type=AgentEventType.PLAN_CREATED,
            payload={"goal": goal, "task_count": len(tasks)}
        ))
        
        return tasks
