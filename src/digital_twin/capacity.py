import logging
from typing import Dict
from .models import PlatformStateSnapshot

logger = logging.getLogger(__name__)

class CapacityPlanner:
    """Simulates infrastructure capacity to forecast requirements."""
    
    def __init__(self):
        pass

    def forecast_scaling_requirements(self, state: PlatformStateSnapshot) -> Dict[str, float]:
        """Identifies components that need scaling based on current utilization."""
        recommendations = {}
        for comp_id, comp in state.components.items():
            if comp.utilization_pct > 80.0:
                # Recommend scaling by 25% if utilization is > 80%
                recommendations[comp_id] = comp.capacity.cpu_cores * 0.25 if comp.capacity.cpu_cores else 1.0
                logger.debug(f"Capacity warning: {comp_id} at {comp.utilization_pct}%")
        return recommendations
