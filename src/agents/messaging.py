from .models import AgentMessage
from .mailbox import Mailbox
from .registry import AgentRegistry

class MessagingBus:
    """Routes messages between agents."""
    
    def __init__(self, registry: AgentRegistry, mailbox: Mailbox):
        self.registry = registry
        self.mailbox = mailbox
        
    def send(self, message: AgentMessage) -> bool:
        receiver = self.registry.get_agent(message.receiver_id)
        if not receiver:
            return False
            
        self.mailbox.deliver(message)
        return True
