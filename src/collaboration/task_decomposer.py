from .models import Goal, DecomposedTask, GoalState
from .events import acf_events, ACFEvent, ACFEventType

class TaskDecomposer:
    """Stub for LLM-based goal decomposition."""
    
    def decompose(self, goal: Goal):
        goal.state = GoalState.DECOMPOSING
        acf_events.emit(ACFEvent(
            event_type=ACFEventType.GOAL_DECOMPOSING,
            goal_id=goal.goal_id,
            tenant_id=goal.tenant_id
        ))
        
        # In a real system, an LLM would break this down.
        # We'll stub a predefined breakdown for testing based on goal description.
        if "YouTube" in goal.description:
            goal.tasks = [
                DecomposedTask(capability_required="Research", payload={"topic": goal.description}),
                DecomposedTask(capability_required="Render Video", payload={})
            ]
            
        goal.state = GoalState.DELEGATING
        acf_events.emit(ACFEvent(
            event_type=ACFEventType.GOAL_DECOMPOSED,
            goal_id=goal.goal_id,
            tenant_id=goal.tenant_id
        ))
