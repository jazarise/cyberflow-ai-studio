from typing import List, Dict
from .models import ExecutionPlan
from .events import ape_events, APEEvent, APEEventType

class DependencyGraph:
    """Provides topological sorting and DAG utilities."""
    
    def get_topological_sort(self, plan: ExecutionPlan) -> List[str]:
        # Kahn's algorithm
        in_degree = {node_id: 0 for node_id in plan.nodes}
        for node in plan.nodes.values():
            for dep in node.dependencies:
                if dep in in_degree:
                    in_degree[node.node_id] += 1
                    
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        sorted_nodes = []
        
        while queue:
            current = queue.pop(0)
            sorted_nodes.append(current)
            
            # Find nodes that depend on current
            for node in plan.nodes.values():
                if current in node.dependencies:
                    in_degree[node.node_id] -= 1
                    if in_degree[node.node_id] == 0:
                        queue.append(node.node_id)
                        
        if len(sorted_nodes) == len(plan.nodes):
            ape_events.emit(APEEvent(
                event_type=APEEventType.DEPENDENCY_GRAPH_BUILT,
                plan_id=plan.plan_id
            ))
            return sorted_nodes
        return [] # Cycle detected, Kahn's couldn't process all nodes
