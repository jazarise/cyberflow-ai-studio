import logging
from typing import List, Dict, Optional
from .models import Goal, Priority, PlatformState
from .events import autonomy_events, AutonomyEvent, AutonomyEventType

logger = logging.getLogger(__name__)

class GoalManager:
    """Represents operational goals with priorities and dependencies."""
    
    def __init__(self):
        self.active_goals: Dict[str, Goal] = {}
        # Predefined system goals
        self._initialize_system_goals()

    def _initialize_system_goals(self):
        goals = [
            Goal(tenant_id="system", description="Restore failed workflows", priority=Priority.HIGH),
            Goal(tenant_id="system", description="Protect platform availability", priority=Priority.HIGH),
            Goal(tenant_id="system", description="Reduce security risk", priority=Priority.HIGH),
            Goal(tenant_id="system", description="Reduce AI cost", priority=Priority.MEDIUM),
            Goal(tenant_id="system", description="Improve throughput", priority=Priority.MEDIUM),
            Goal(tenant_id="system", description="Reduce queue latency", priority=Priority.MEDIUM),
            Goal(tenant_id="system", description="Reorganize storage", priority=Priority.LOW),
            Goal(tenant_id="system", description="Optimize cache", priority=Priority.LOW),
            Goal(tenant_id="system", description="Refresh embeddings", priority=Priority.LOW),
        ]
        for goal in goals:
            self.active_goals[goal.goal_id] = goal

    def add_goal(self, goal: Goal):
        self.active_goals[goal.goal_id] = goal
        
    def select_goal_for_situation(self, situation: str, state: PlatformState) -> Optional[Goal]:
        """Selects the most appropriate goal based on the detected situation."""
        logger.info(f"Selecting goal for situation: {situation}")
        selected_goal = None
        
        if "High render queue depth" in situation:
            selected_goal = self._find_goal_by_description("Reduce queue latency")
        elif "Failed jobs detected" in situation:
            selected_goal = self._find_goal_by_description("Restore failed workflows")
        elif "Security alerts active" in situation:
            selected_goal = self._find_goal_by_description("Reduce security risk")
            
        if selected_goal:
            autonomy_events.emit(AutonomyEvent(
                event_type=AutonomyEventType.GOAL_SELECTED,
                goal_id=selected_goal.goal_id,
                payload={"situation": situation, "priority": selected_goal.priority}
            ))
            logger.info(f"Goal selected: {selected_goal.description} ({selected_goal.priority})")
        
        return selected_goal

    def _find_goal_by_description(self, desc: str) -> Optional[Goal]:
        for goal in self.active_goals.values():
            if goal.description == desc:
                return goal
        return None
