import logging
from typing import Dict, Any
from .models import WorkflowGraph
from .nodes import NodeRegistry
from .events import builder_events, BuilderEvent, BuilderEventType

logger = logging.getLogger(__name__)

class SimulatorEngine:
    def __init__(self):
        self.registry = NodeRegistry()
        
    def simulate(self, graph: WorkflowGraph) -> Dict[str, Any]:
        """Dry-runs the graph to estimate costs and resources."""
        logger.info(f"Simulating graph {graph.graph_id}...")
        
        total_cost = 0.0
        node_count = len(graph.nodes)
        
        for node in graph.nodes:
            schema = self.registry.get_schema(node.type)
            if schema:
                total_cost += schema.get("cost_estimate", 0.0)
                
        metrics = {
            "estimated_cost_usd": round(total_cost, 2),
            "node_count": node_count,
            "can_execute": True
        }
        
        builder_events.emit(BuilderEvent(
            event_type=BuilderEventType.SIMULATION_COMPLETED,
            graph_id=graph.graph_id,
            payload=metrics
        ))
        
        return metrics
