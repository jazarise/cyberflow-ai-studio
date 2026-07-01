from typing import Dict
from .models import Playbook

class PlaybookRegistry:
    """Stores automated remediation playbooks."""
    
    def __init__(self):
        self.playbooks: Dict[str, Playbook] = {
            "scale_up": Playbook(
                playbook_id="scale_up",
                name="Scale Up Workers",
                risk_level="LOW",
                actions=["scale_deployment"]
            ),
            "restart_db": Playbook(
                playbook_id="restart_db",
                name="Restart Database",
                risk_level="HIGH",
                actions=["restart_statefulset"]
            )
        }
        
    def get_playbook(self, playbook_id: str) -> Playbook:
        return self.playbooks.get(playbook_id)
