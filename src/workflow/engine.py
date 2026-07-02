import threading
import logging
import traceback
from typing import Dict, Any, List
from src.workflow.agents import AgentRepository, WorkflowRun, WorkflowStep, ExecutionLog
from src.workflow.events import event_bus
from src.workflow.models import Event, EventType

logger = logging.getLogger(__name__)

class WorkflowEngine:
    """Directed Acyclic Graph (DAG) or Sequential Pipeline runner for Agents."""
    
    def __init__(self, agent_repo: AgentRepository = None):
        self.repo = agent_repo or AgentRepository()
        self._agent_registry = {}
        self._register_default_agents()
        
    def _register_default_agents(self):
        from src.agents.specialized.director import StudioDirector
        from src.agents.specialized.research import ResearchAgent
        from src.agents.specialized.writer import WriterAgent
        from src.agents.specialized.reviewer import ReviewerAgent
        from src.agents.specialized.producer import ProducerAgent
        
        self.register_agent(StudioDirector(self.repo))
        self.register_agent(ResearchAgent(self.repo))
        self.register_agent(WriterAgent(self.repo))
        self.register_agent(ReviewerAgent(self.repo))
        self.register_agent(ProducerAgent(self.repo))

    def register_agent(self, agent_instance):
        self._agent_registry[agent_instance.name] = agent_instance
        # Also register in DB
        from src.workflow.agents import AgentModel
        am = AgentModel(
            id=agent_instance.name.lower(),
            name=agent_instance.name,
            role=agent_instance.role,
            capabilities=agent_instance.capabilities
        )
        self.repo.register_agent(am)

    def start_workflow(self, template_name: str, initial_context: Dict[str, Any]) -> str:
        """Starts a workflow in the background and returns the workflow_id."""
        run = WorkflowRun(template_name=template_name, context=initial_context)
        self.repo.create_workflow_run(run)
        
        # Simple hardcoded DAGs for now
        # Ideally this would be loaded from a config or DB
        if template_name == "standard_production":
            agents_sequence = ["StudioDirector", "ResearchAgent", "WriterAgent", "ReviewerAgent", "ProducerAgent"]
        else:
            agents_sequence = [template_name] # Single agent execution
            
        for i, agent_name in enumerate(agents_sequence):
            step = WorkflowStep(
                workflow_id=run.id,
                agent_name=agent_name,
                step_order=i
            )
            self.repo.create_workflow_step(step)
            
        threading.Thread(target=self._execute_workflow, args=(run.id,)).start()
        
        return run.id

    def _execute_workflow(self, workflow_id: str):
        self.repo.update_workflow_run(workflow_id, status="RUNNING")
        event_bus.emit(Event(event_type=EventType.WORKFLOW_STARTED, payload={"workflow_id": workflow_id}))
        
        steps = self.repo.get_workflow_steps(workflow_id)
        current_context = self.repo.get_workflow_run(workflow_id).context
        
        for step in steps:
            agent = self._agent_registry.get(step.agent_name)
            if not agent:
                error_msg = f"Agent {step.agent_name} not found in registry."
                self.repo.update_workflow_step(step.id, status="FAILED", error_message=error_msg)
                self._fail_workflow(workflow_id, error_msg)
                return
                
            success = agent.run(step.id, workflow_id, current_context)
            
            if success:
                # Merge output data into context for the next agent
                updated_step = next(s for s in self.repo.get_workflow_steps(workflow_id) if s.id == step.id)
                current_context.update(updated_step.output_data)
                self.repo.update_workflow_run(workflow_id, status="RUNNING", context=current_context)
            else:
                self._fail_workflow(workflow_id, f"Agent {step.agent_name} failed.")
                return
                
        self.repo.update_workflow_run(workflow_id, status="COMPLETED")
        event_bus.emit(Event(event_type=EventType.WORKFLOW_COMPLETED, payload={"workflow_id": workflow_id}))

    def _fail_workflow(self, workflow_id: str, reason: str):
        self.repo.update_workflow_run(workflow_id, status="FAILED")
        event_bus.emit(Event(event_type=EventType.WORKFLOW_FAILED, payload={
            "workflow_id": workflow_id,
            "reason": reason
        }))

# Global singleton
workflow_engine = WorkflowEngine()
