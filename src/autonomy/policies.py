import logging
from typing import List
from .models import CandidatePlan, PolicyResult, Policy, ConfidenceLevel
from .events import autonomy_events, AutonomyEvent, AutonomyEventType

logger = logging.getLogger(__name__)

class PolicyEngine:
    def __init__(self):
        self.policies = [
            Policy(
                name="Governance Rules",
                require_review=True,
                max_cost=100.0,
                minimum_confidence=ConfidenceLevel.LOW,
                allowed_actions=["Retry failed job", "Restart idle worker", "Scale queue within limits", "Add worker", "Delay low-priority jobs", "Notify operator"],
                denied_actions=["Disable security controls", "Ignore audit logging", "Bypass authentication", "Escalate privileges automatically"]
            ),
            Policy(
                name="Requires Approval Actions",
                require_review=True,
                max_cost=100.0,
                minimum_confidence=ConfidenceLevel.LOW,
                allowed_actions=["Delete assets", "Publish content", "Rotate credentials", "Modify production workflows"],
                denied_actions=[]
            )
        ]

    def evaluate(self, plan: CandidatePlan) -> PolicyResult:
        """Evaluates a candidate plan against governance policies."""
        logger.info(f"Evaluating policy for plan {plan.plan_id} (Action: {plan.action_name})")
        
        violations = []
        requires_approval = False
        is_allowed = True
        matched_policy = "Default Policy"

        # Check explicit denials
        for policy in self.policies:
            if plan.action_name in policy.denied_actions:
                violations.append(f"Action '{plan.action_name}' is explicitly denied by {policy.name}.")
                is_allowed = False
                matched_policy = policy.name
                break

        # If not denied, check if it explicitly requires approval or exceeds limits
        if is_allowed:
            for policy in self.policies:
                if plan.action_name in policy.allowed_actions:
                    matched_policy = policy.name
                    if policy.require_review:
                        requires_approval = True
                    # Let's override require_review based on Action Type from Prompt.
                    if plan.action_name in ["Retry failed job", "Restart idle worker", "Scale queue within limits", "Add worker", "Delay low-priority jobs", "Notify operator"]:
                        requires_approval = False # These are "Allowed" (can execute automatically if low risk)
                    else:
                        requires_approval = True # These are "Requires Approval"
                        
                    if plan.cost_estimate > policy.max_cost:
                        violations.append(f"Estimated cost ${plan.cost_estimate} exceeds max allowed ${policy.max_cost} in {policy.name}")
                        requires_approval = True
                    break
            else:
                # If action is not explicitly listed in any policy, default to require review
                requires_approval = True
                matched_policy = "Fallback Policy (Unlisted Action)"

        # If denied by policy, but we still generate a result, it shouldn't execute
        if not is_allowed:
            requires_approval = True # Can't be automated if denied
            
        result = PolicyResult(
            is_allowed=is_allowed,
            requires_approval=requires_approval,
            violations=violations,
            policy_reference=matched_policy
        )

        event_type = AutonomyEventType.POLICY_APPROVED if (is_allowed and not violations) else AutonomyEventType.POLICY_DENIED
        
        autonomy_events.emit(AutonomyEvent(
            event_type=event_type,
            action=plan.action_name,
            policy_reference=matched_policy,
            payload={"violations": violations, "requires_approval": requires_approval}
        ))
        
        return result
