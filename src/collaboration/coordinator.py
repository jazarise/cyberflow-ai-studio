from src.agents.scheduler import TaskScheduler
from src.agents.models import Task
from .models import Goal, Team
from .events import acf_events, ACFEvent, ACFEventType

class Coordinator:
    """Delegates decomposed tasks to the underlying MAOS scheduler."""
    
    def __init__(self, scheduler: TaskScheduler):
        self.scheduler = scheduler
        
    def execute_goal(self, goal: Goal, team: Team) -> bool:
        acf_events.emit(ACFEvent(
            event_type=ACFEventType.COLLABORATION_STARTED,
            goal_id=goal.goal_id,
            team_id=team.team_id,
            tenant_id=goal.tenant_id
        ))
        
        all_success = True
        for d_task in goal.tasks:
            # Wrap the decomposed ACF task into a MAOS execution task
            maos_task = Task(capability_name=d_task.capability_required, payload=d_task.payload)
            
            # Use the scheduler to run it
            success = self.scheduler.schedule(maos_task, goal.tenant_id)
            if success:
                d_task.status = "COMPLETED"
                d_task.assigned_agent_id = maos_task.assigned_agent
                acf_events.emit(ACFEvent(
                    event_type=ACFEventType.TASK_DELEGATED,
                    goal_id=goal.goal_id,
                    tenant_id=goal.tenant_id,
                    payload={"agent_id": maos_task.assigned_agent}
                ))
            else:
                d_task.status = "FAILED"
                all_success = False
                
        return all_success
