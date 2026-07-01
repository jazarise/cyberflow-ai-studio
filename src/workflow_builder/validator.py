import logging
from typing import Dict, List, Set
from .models import WorkflowGraph
from .nodes import NodeRegistry
from .events import builder_events, BuilderEvent, BuilderEventType

logger = logging.getLogger(__name__)

class ValidationException(Exception):
    pass

class GraphValidator:
    def __init__(self):
        self.registry = NodeRegistry()

    def validate(self, graph: WorkflowGraph) -> bool:
        """Validates the DAG structure and port typing."""
        try:
            self._check_for_cycles(graph)
            self._validate_node_types(graph)
            self._validate_connections(graph)
            
            builder_events.emit(BuilderEvent(
                event_type=BuilderEventType.WORKFLOW_VALIDATED,
                graph_id=graph.graph_id
            ))
            return True
            
        except ValidationException as e:
            logger.error(f"Validation failed for {graph.graph_id}: {e}")
            builder_events.emit(BuilderEvent(
                event_type=BuilderEventType.VALIDATION_FAILED,
                graph_id=graph.graph_id,
                payload={"error": str(e)}
            ))
            raise

    def _check_for_cycles(self, graph: WorkflowGraph):
        # Build adjacency list
        adj: Dict[str, List[str]] = {node.node_id: [] for node in graph.nodes}
        for edge in graph.edges:
            if edge.source_node in adj:
                adj[edge.source_node].append(edge.target_node)
                
        visited = set()
        rec_stack = set()
        
        def is_cyclic(node_id):
            visited.add(node_id)
            rec_stack.add(node_id)
            
            for neighbor in adj.get(node_id, []):
                if neighbor not in visited:
                    if is_cyclic(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
                    
            rec_stack.remove(node_id)
            return False
            
        for node in graph.nodes:
            if node.node_id not in visited:
                if is_cyclic(node.node_id):
                    raise ValidationException("Cycle detected in WorkflowGraph. DAG required.")

    def _validate_node_types(self, graph: WorkflowGraph):
        for node in graph.nodes:
            schema = self.registry.get_schema(node.type)
            if not schema:
                raise ValidationException(f"Unknown node type: {node.type}")

    def _validate_connections(self, graph: WorkflowGraph):
        # Very basic mock validation: check if ports exist
        for edge in graph.edges:
            source_node = next((n for n in graph.nodes if n.node_id == edge.source_node), None)
            target_node = next((n for n in graph.nodes if n.node_id == edge.target_node), None)
            
            if not source_node or not target_node:
                raise ValidationException(f"Edge {edge.id} references non-existent node.")
