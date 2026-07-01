import logging
from typing import Dict, List, Optional
from .models import AutonomousDecision

logger = logging.getLogger(__name__)

class AutonomyMemory:
    """Tracks previous decisions and outcomes to provide feedback loops."""
    def __init__(self):
        self.decision_history: Dict[str, AutonomousDecision] = {}

    def record_decision(self, decision: AutonomousDecision):
        self.decision_history[decision.decision_id] = decision
        logger.debug(f"Recorded decision {decision.decision_id} in memory.")

    def get_decision(self, decision_id: str) -> Optional[AutonomousDecision]:
        return self.decision_history.get(decision_id)

    def get_history_for_tenant(self, tenant_id: str) -> List[AutonomousDecision]:
        return [d for d in self.decision_history.values() if d.tenant_id == tenant_id]

    def get_all(self) -> List[AutonomousDecision]:
        return list(self.decision_history.values())
