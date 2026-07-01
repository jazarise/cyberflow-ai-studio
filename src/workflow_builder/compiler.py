import logging
from typing import List, Dict, Any
from .models import WorkflowGraph
from .validator import GraphValidator

logger = logging.getLogger(__name__)

class WorkflowCompiler:
    def __init__(self):
        self.validator = GraphValidator()

    def compile(self, graph: WorkflowGraph) -> List[Dict[str, Any]]:
        """
        Translates a Visual WorkflowGraph into a sequential execution plan
        compatible with the AutonomyManager (Sprint 2.10).
        """
        logger.info(f"Compiling visual workflow {graph.graph_id}...")
        
        # 1. Validate
        self.validator.validate(graph)
        
        # 2. Topological Sort
        # Build adjacency list & in-degrees
        adj: Dict[str, List[str]] = {n.node_id: [] for n in graph.nodes}
        in_degree: Dict[str, int] = {n.node_id: 0 for n in graph.nodes}
        
        for edge in graph.edges:
            adj[edge.source_node].append(edge.target_node)
            in_degree[edge.target_node] += 1
            
        # Queue for nodes with no incoming edges
        queue = [n_id for n_id, deg in in_degree.items() if deg == 0]
        sorted_nodes = []
        
        while queue:
            curr = queue.pop(0)
            sorted_nodes.append(curr)
            
            for neighbor in adj[curr]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
                    
        if len(sorted_nodes) != len(graph.nodes):
            raise RuntimeError("Topological sort failed. Graph may contain unvalidated cycles.")
            
        # 3. Emit Execution Plan
        # This plan mimics what the AutonomyEngine expects.
        execution_plan = []
        for n_id in sorted_nodes:
            node = next(n for n in graph.nodes if n.node_id == n_id)
            task = {
                "task_id": node.node_id,
                "type": node.type,
                "action": f"Execute {node.label}",
                "config": node.config
            }
            execution_plan.append(task)
            
        logger.info(f"Successfully compiled {len(execution_plan)} tasks.")
        return execution_plan
