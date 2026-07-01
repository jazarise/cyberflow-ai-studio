class CycleDetectedError(Exception):
    pass

class MissingPrerequisiteError(Exception):
    pass

class PrerequisiteEngine:
    @staticmethod
    def validate_dag(graph) -> bool:
        """Detects cycles using DFS. Throws CycleDetectedError if found."""
        visited = set()
        rec_stack = set()
        
        def is_cyclic(node_id: str):
            visited.add(node_id)
            rec_stack.add(node_id)
            
            node = graph.get_node(node_id)
            if not node:
                raise MissingPrerequisiteError(f"Node {node_id} does not exist.")
                
            for prereq in node.prerequisites:
                if prereq not in visited:
                    if is_cyclic(prereq):
                        return True
                elif prereq in rec_stack:
                    return True
                    
            rec_stack.remove(node_id)
            return False
            
        for node_id in graph.nodes:
            if node_id not in visited:
                if is_cyclic(node_id):
                    raise CycleDetectedError(f"Cycle detected involving {node_id}")
                    
        return True

    @staticmethod
    def are_prerequisites_met(node_id: str, graph, completed_ids: set[str]) -> bool:
        node = graph.get_node(node_id)
        if not node:
            return False
        return all(prereq in completed_ids for prereq in node.prerequisites)
