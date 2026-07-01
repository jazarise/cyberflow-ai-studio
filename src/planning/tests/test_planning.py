import pytest
from src.planning.planner import AutonomousPlanner
from src.planning.models import PlanState, NodeState, ExecutionPlan, PlanNode
from src.planning.dependency_graph import DependencyGraph
from src.planning.validator import PlanValidator

@pytest.fixture
def planner_setup():
    return AutonomousPlanner()

def test_full_planning_lifecycle(planner_setup):
    planner = planner_setup
    
    # 1. Generate plan
    plan = planner.generate_plan(
        goal_description="Publish a YouTube networking course.",
        tenant_id="tenant-1"
    )
    
    # Should decompose into 3 nodes and validate successfully
    assert plan.state == PlanState.APPROVED
    assert len(plan.nodes) == 3
    assert plan.version == 1
    
    # Check risk assessment
    assert len(plan.risks) == 1
    assert plan.risks[0].impact == "High"
    
    # 2. Simulate execution failure and replanning
    first_node_id = list(plan.nodes.keys())[0]
    planner.handle_failure(plan, first_node_id)
    
    assert plan.state == PlanState.REPLANNED
    assert plan.version == 2
    assert plan.nodes[first_node_id].state == NodeState.PENDING

def test_cycle_detection():
    # Setup manual plan with cycle
    plan = ExecutionPlan(goal_id="g1", tenant_id="t1")
    
    node_a = PlanNode(name="A", capability_required="cap")
    node_b = PlanNode(name="B", capability_required="cap", dependencies=[node_a.node_id])
    node_c = PlanNode(name="C", capability_required="cap", dependencies=[node_b.node_id])
    
    # Introduce cycle: A depends on C
    node_a.dependencies.append(node_c.node_id)
    
    plan.nodes[node_a.node_id] = node_a
    plan.nodes[node_b.node_id] = node_b
    plan.nodes[node_c.node_id] = node_c
    
    # Validate
    graph = DependencyGraph()
    validator = PlanValidator(graph)
    
    is_valid = validator.validate(plan)
    
    assert is_valid is False
    assert plan.state == PlanState.FAILED

def test_topological_sort():
    plan = ExecutionPlan(goal_id="g1", tenant_id="t1")
    
    node_a = PlanNode(name="A", capability_required="cap")
    node_b = PlanNode(name="B", capability_required="cap", dependencies=[node_a.node_id])
    node_c = PlanNode(name="C", capability_required="cap", dependencies=[node_b.node_id])
    
    plan.nodes[node_a.node_id] = node_a
    plan.nodes[node_b.node_id] = node_b
    plan.nodes[node_c.node_id] = node_c
    
    graph = DependencyGraph()
    sorted_nodes = graph.get_topological_sort(plan)
    
    assert len(sorted_nodes) == 3
    assert sorted_nodes[0] == node_a.node_id
    assert sorted_nodes[1] == node_b.node_id
    assert sorted_nodes[2] == node_c.node_id
