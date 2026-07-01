class ApprovalManager:
    """Gates execution based on risk and policies."""
    
    def is_approved(self, recommendation) -> bool:
        # Auto-approve LOW risk, block HIGH risk for manual (stubbed)
        return recommendation.playbook.risk_level == "LOW"
