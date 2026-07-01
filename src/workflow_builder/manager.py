import logging
from .models import WorkflowGraph
from .validator import GraphValidator
from .simulator import SimulatorEngine
from .compiler import WorkflowCompiler
from .debugger import WorkflowDebugger

logger = logging.getLogger(__name__)

class VisualWorkflowManager:
    """Facade for the Visual Workflow Builder (No-Code)."""
    
    def __init__(self):
        self.validator = GraphValidator()
        self.simulator = SimulatorEngine()
        self.compiler = WorkflowCompiler()
        self.debugger = WorkflowDebugger()

    def deploy_workflow(self, graph: WorkflowGraph):
        """End-to-end validation, simulation, and compilation pipeline."""
        
        # 1. Validate
        self.validator.validate(graph)
        
        # 2. Simulate
        metrics = self.simulator.simulate(graph)
        logger.info(f"Simulation metrics: {metrics}")
        
        # 3. Compile
        plan = self.compiler.compile(graph)
        
        return plan
