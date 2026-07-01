from typing import Dict, List
from .models import Port, PortType

class NodeRegistry:
    """Registry defining the schemas for available workflow nodes."""
    
    def __init__(self):
        self.schemas: Dict[str, dict] = {
            "ResearchNode": {
                "inputs": [Port(name="topic", type=PortType.STRING)],
                "outputs": [Port(name="data", type=PortType.JSON)],
                "cost_estimate": 0.05
            },
            "ScriptNode": {
                "inputs": [Port(name="data", type=PortType.JSON)],
                "outputs": [Port(name="script", type=PortType.STRING)],
                "cost_estimate": 0.10
            },
            "ConditionNode": {
                "inputs": [Port(name="value", type=PortType.BOOLEAN)],
                "outputs": [
                    Port(name="true_branch", type=PortType.BOOLEAN),
                    Port(name="false_branch", type=PortType.BOOLEAN)
                ],
                "cost_estimate": 0.0
            }
        }

    def get_schema(self, node_type: str) -> dict:
        return self.schemas.get(node_type, {})
