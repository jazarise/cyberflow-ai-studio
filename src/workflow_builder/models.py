from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from enum import Enum

class PortType(str, Enum):
    STRING = "STRING"
    INTEGER = "INTEGER"
    JSON = "JSON"
    BOOLEAN = "BOOLEAN"
    ASSET_REF = "ASSET_REF"

class Port(BaseModel):
    name: str
    type: PortType

class NodeDef(BaseModel):
    node_id: str
    type: str # e.g., 'ResearchNode', 'ConditionNode'
    label: str
    config: Dict[str, Any] = Field(default_factory=dict)
    # Inputs/Outputs are dynamic based on type, but tracked in graph

class Edge(BaseModel):
    id: str
    source_node: str
    source_port: str
    target_node: str
    target_port: str

class WorkflowGraph(BaseModel):
    graph_id: str
    name: str
    nodes: List[NodeDef] = Field(default_factory=list)
    edges: List[Edge] = Field(default_factory=list)
    version: int = 1
