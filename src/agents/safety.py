import logging
from typing import Dict, Any
from .events import agent_events, AgentEvent, AgentEventType

logger = logging.getLogger(__name__)

class SafetyEnforcer:
    """Validates all agent actions against policy before execution."""
    
    def __init__(self):
        self.min_confidence_threshold = 0.80
        
    def enforce_tool_execution(self, agent_id: str, tool_id: str, context: Dict[str, Any]) -> bool:
        """Ensure an agent is allowed to execute a specific tool."""
        
        # Mock policy check: Example of blocking a destructive action
        if tool_id == "delete_database":
            logger.warning(f"Safety Violation: Agent {agent_id} attempted destructive tool {tool_id}")
            agent_events.emit(AgentEvent(
                event_type=AgentEventType.POLICY_DENIED,
                agent_id=agent_id,
                payload={"reason": "DESTRUCTIVE_TOOL_BLOCKED"}
            ))
            return False
            
        logger.info(f"Safety check passed for Agent {agent_id} -> {tool_id}")
        return True
        
    def enforce_confidence(self, agent_id: str, task_id: str, confidence: float) -> bool:
        """Require human approval if confidence is too low."""
        if confidence < self.min_confidence_threshold:
            logger.warning(f"Safety Violation: Agent {agent_id} confidence {confidence} < {self.min_confidence_threshold}")
            agent_events.emit(AgentEvent(
                event_type=AgentEventType.POLICY_DENIED,
                agent_id=agent_id,
                task_id=task_id,
                payload={"reason": "CONFIDENCE_TOO_LOW"}
            ))
            return False
            
        return True
