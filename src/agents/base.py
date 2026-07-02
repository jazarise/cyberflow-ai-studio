from abc import ABC, abstractmethod
import time
import logging
import traceback
from typing import Dict, Any, Optional, Tuple
from src.workflow.agents import AgentRepository, ExecutionLog, WorkflowStep
from src.workflow.events import event_bus
from src.workflow.models import Event, EventType

logger = logging.getLogger(__name__)

class CyberFlowAgent(ABC):
    """Base class for all autonomous AI agents in CyberFlow Studio."""
    
    name: str = "BaseAgent"
    role: str = "Base Role"
    capabilities: list = []
    
    def __init__(self, repo: AgentRepository = None):
        self.repo = repo or AgentRepository()
        
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """
        Executes the agent's core logic.
        Returns: (success_bool, output_data_dict, error_message_str)
        """
        pass
        
    def run(self, step_id: str, workflow_id: str, context: Dict[str, Any], max_retries: int = 3) -> bool:
        """
        Wrapper that handles retries, database logging, and WebSocket event emissions.
        """
        self._log(workflow_id, step_id, "INFO", f"{self.name} started execution.")
        
        # Broadcast Agent Started
        event_bus.emit(Event(event_type=EventType.AGENT_STARTED, payload={
            "workflow_id": workflow_id,
            "step_id": step_id,
            "agent_name": self.name
        }))
        
        self.repo.update_workflow_step(step_id, status="RUNNING")
        
        attempt = 0
        success = False
        output = {}
        error_msg = None
        
        while attempt <= max_retries and not success:
            try:
                if attempt > 0:
                    self._log(workflow_id, step_id, "WARNING", f"{self.name} retrying... (Attempt {attempt+1}/{max_retries+1})")
                    self.repo.update_workflow_step(step_id, status="RUNNING", increment_retry=True)
                    time.sleep(2 ** attempt)
                    
                success, output, error_msg = self.execute(context)
                
            except Exception as e:
                error_msg = f"{str(e)}\n{traceback.format_exc()}"
                success = False
                
            if not success:
                self._log(workflow_id, step_id, "ERROR", f"{self.name} execution failed: {error_msg}")
            
            attempt += 1

        if success:
            self._log(workflow_id, step_id, "INFO", f"{self.name} completed successfully.")
            self.repo.update_workflow_step(step_id, status="COMPLETED", output_data=output)
            event_bus.emit(Event(event_type=EventType.AGENT_COMPLETED, payload={
                "workflow_id": workflow_id,
                "step_id": step_id,
                "agent_name": self.name,
                "output": output
            }))
            return True
        else:
            self._log(workflow_id, step_id, "ERROR", f"{self.name} failed after {attempt} attempts.")
            self.repo.update_workflow_step(step_id, status="FAILED", error_message=error_msg)
            event_bus.emit(Event(event_type=EventType.AGENT_FAILED, payload={
                "workflow_id": workflow_id,
                "step_id": step_id,
                "agent_name": self.name,
                "error": error_msg
            }))
            return False

    def _log(self, workflow_id: str, step_id: str, level: str, message: str):
        logger.log(getattr(logging, level), f"[{self.name}] {message}")
        self.repo.add_log(ExecutionLog(
            workflow_id=workflow_id,
            step_id=step_id,
            agent_name=self.name,
            level=level,
            message=message
        ))
