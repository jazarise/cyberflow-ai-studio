from typing import Optional
from .models import DecisionContext, DecisionOutcome
from .context import ContextCollector
from .alternatives import AlternativeGenerator
from .scoring import ScoringEngine
from .optimizer import DecisionOptimizer
from .simulator import Simulator
from .explanation import ExplanationGenerator
from .confidence import ConfidenceScorer
from .governance import GovernanceEnforcer
from .approvals import ApprovalsManager
from .events import adie_events, ADIEEvent, ADIEEventType

class DecisionEngine:
    """Orchestrates the entire decision intelligence lifecycle."""
    
    def __init__(self):
        self.context_collector = ContextCollector()
        self.alternative_gen = AlternativeGenerator()
        self.scorer = ScoringEngine()
        self.optimizer = DecisionOptimizer()
        self.simulator = Simulator()
        self.explainer = ExplanationGenerator()
        self.confidence = ConfidenceScorer()
        self.governance = GovernanceEnforcer()
        self.approvals = ApprovalsManager()

    def make_decision(self, goal: str, tenant_id: str, budget: float = 100.0) -> DecisionOutcome:
        # 1. Request Received
        adie_events.emit(ADIEEvent(
            event_type=ADIEEventType.DECISION_REQUESTED,
            tenant_id=tenant_id,
            payload={"goal": goal}
        ))
        
        # 2. Context Collection
        ctx = self.context_collector.collect(goal, tenant_id, budget)
        
        # 3. Alternative Generation
        alts = self.alternative_gen.generate(ctx)
        
        # 4. Filter by Governance
        valid_alts = [a for a in alts if self.governance.validate(ctx, a)]
        
        if not valid_alts:
            adie_events.emit(ADIEEvent(
                event_type=ADIEEventType.DECISION_REJECTED,
                tenant_id=tenant_id,
                payload={"reason": "No valid alternatives passed governance."}
            ))
            return DecisionOutcome(tenant_id=tenant_id, context=ctx, alternatives=alts)
            
        # 5. Multi-Criteria Scoring
        self.scorer.score(ctx, valid_alts)
        
        # 6. Optimization
        best = self.optimizer.select_best(valid_alts)
        
        # 7. Simulation
        self.simulator.simulate(best)
        
        # 8. Explainability & Confidence
        conf = self.confidence.score(best, valid_alts)
        expl = self.explainer.generate(best, valid_alts, ["Budget Check", "Latency Check"])
        
        # 9. Assembly
        outcome = DecisionOutcome(
            tenant_id=tenant_id,
            context=ctx,
            alternatives=valid_alts,
            selected_alternative=best,
            explanation=expl,
            confidence_score=conf
        )
        
        adie_events.emit(ADIEEvent(
            event_type=ADIEEventType.DECISION_SELECTED,
            tenant_id=tenant_id,
            decision_id=outcome.decision_id,
            payload={"selected": best.name}
        ))
        
        # 10. Approvals
        self.approvals.check_approval_required(outcome)
        
        return outcome
