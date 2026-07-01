import pytest
from src.workflow_builder.models import WorkflowGraph, NodeDef, Edge
from src.workflow_builder.validator import ValidationException
from src.workflow_builder.manager import VisualWorkflowManager

def _create_valid_graph():
    return WorkflowGraph(
        graph_id="g1",
        name="Test Flow",
        nodes=[
            NodeDef(node_id="n1", type="ResearchNode", label="Research API"),
            NodeDef(node_id="n2", type="ScriptNode", label="Generate Script")
        ],
        edges=[
            Edge(id="e1", source_node="n1", source_port="data", target_node="n2", target_port="data")
        ]
    )
    
def _create_cyclic_graph():
    graph = _create_valid_graph()
    # Add a cycle n2 -> n1
    graph.edges.append(
        Edge(id="e2", source_node="n2", source_port="script", target_node="n1", target_port="topic")
    )
    return graph

def test_graph_validation_success():
    manager = VisualWorkflowManager()
    graph = _create_valid_graph()
    # Should not raise
    manager.validator.validate(graph)

def test_graph_validation_cycle_detection():
    manager = VisualWorkflowManager()
    graph = _create_cyclic_graph()
    
    with pytest.raises(ValidationException, match="Cycle detected"):
        manager.validator.validate(graph)

def test_graph_simulation():
    manager = VisualWorkflowManager()
    graph = _create_valid_graph()
    
    metrics = manager.simulator.simulate(graph)
    assert metrics["node_count"] == 2
    assert metrics["estimated_cost_usd"] > 0.0

def test_workflow_compilation():
    manager = VisualWorkflowManager()
    graph = _create_valid_graph()
    
    plan = manager.deploy_workflow(graph)
    
    assert len(plan) == 2
    # Topological sort should guarantee n1 executes before n2
    assert plan[0]["task_id"] == "n1"
    assert plan[1]["task_id"] == "n2"

def test_debugger_breakpoints():
    manager = VisualWorkflowManager()
    
    manager.debugger.add_breakpoint("n2")
    assert manager.debugger.check_breakpoint("n2") is True
    assert manager.debugger.check_breakpoint("n1") is False
