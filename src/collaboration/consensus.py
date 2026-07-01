from typing import List, Optional
from .models import ConsensusVote, ConsensusProtocol
from .events import acf_events, ACFEvent, ACFEventType

class ConsensusEngine:
    """Calculates mathematical consensus among agent votes."""
    
    def resolve_votes(self, votes: List[ConsensusVote], protocol: ConsensusProtocol) -> Optional[str]:
        if not votes:
            return None
            
        if protocol == ConsensusProtocol.MAJORITY_VOTE:
            tallies = {}
            for v in votes:
                tallies[v.proposal_id] = tallies.get(v.proposal_id, 0) + 1
                
            winning_proposal = max(tallies, key=tallies.get)
            acf_events.emit(ACFEvent(
                event_type=ACFEventType.CONSENSUS_REACHED,
                payload={"winning_proposal": winning_proposal, "votes": tallies[winning_proposal]}
            ))
            return winning_proposal
            
        return None
