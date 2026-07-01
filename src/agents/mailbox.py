from typing import Dict, List
from .models import AgentMessage

class Mailbox:
    """Localized queue for messages directed to an agent."""
    def __init__(self):
        self.queues: Dict[str, List[AgentMessage]] = {}
        
    def deliver(self, message: AgentMessage):
        if message.receiver_id not in self.queues:
            self.queues[message.receiver_id] = []
        self.queues[message.receiver_id].append(message)
        
    def read(self, agent_id: str) -> List[AgentMessage]:
        return self.queues.pop(agent_id, [])
