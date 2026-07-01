from .models import OptimizationOpportunity, OptimizationProposal
from .events import aloe_events, ALOEEvent, ALOEEventType

class PromptOptimizer:
    """Refines prompt structures for cost/latency."""
    
    def generate_proposal(self, opp: OptimizationOpportunity) -> OptimizationProposal:
        prop = OptimizationProposal(
            opportunity_id=opp.opportunity_id,
            target=opp.target,
            tenant_id=opp.tenant_id,
            current_state="Write a detailed summary of the network protocols.",
            proposed_state="Summarize network protocols (max 200 words).",
            rationale="Reduces output token cost while maintaining semantic value."
        )
        
        aloe_events.emit(ALOEEvent(
            event_type=ALOEEventType.OPTIMIZATION_PROPOSED,
            tenant_id=opp.tenant_id,
            payload={"proposal_id": prop.proposal_id}
        ))
        
        return prop
