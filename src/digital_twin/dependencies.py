import logging
from typing import Dict, List
from .models import ComponentState, PlatformStateSnapshot

logger = logging.getLogger(__name__)

class DependencyMapper:
    """Tracks logical dependencies between platform components."""
    
    def __init__(self):
        pass

    def get_dependents(self, state: PlatformStateSnapshot, component_id: str) -> List[ComponentState]:
        """Returns components that depend on the given component."""
        dependents = []
        for comp in state.components.values():
            if component_id in comp.dependencies:
                dependents.append(comp)
        return dependents

    def get_upstream(self, state: PlatformStateSnapshot, component_id: str) -> List[ComponentState]:
        """Returns components that the given component depends on."""
        upstream = []
        comp = state.components.get(component_id)
        if comp:
            for dep_id in comp.dependencies:
                dep_comp = state.components.get(dep_id)
                if dep_comp:
                    upstream.append(dep_comp)
        return upstream
