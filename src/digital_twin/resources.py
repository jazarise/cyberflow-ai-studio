import logging
from .models import ComponentState, ResourceDefinition

logger = logging.getLogger(__name__)

class ResourceCalculator:
    """Calculates resource constraints and availability."""
    
    def __init__(self):
        pass

    def check_saturation(self, component: ComponentState) -> bool:
        """Returns True if the component is near capacity saturation."""
        return component.utilization_pct > 85.0

    def estimate_capacity_needs(self, current_utilization: float, target_utilization: float, current_capacity: float) -> float:
        """Estimates required capacity to achieve target utilization."""
        if current_utilization == 0:
             return current_capacity
        # Basic linear projection
        needed_total = (current_capacity * current_utilization) / target_utilization
        return max(0.0, needed_total - current_capacity)
