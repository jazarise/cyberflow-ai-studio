from typing import List
from .models import CostEstimate

class CostTracker:
    def __init__(self):
        # MVP: Mock aggregate storage
        self._mock_usage = {
            "Gemini": {"usage": 450000, "rate": 0.00002, "metric": "tokens"},
            "OpenAI": {"usage": 150000, "rate": 0.00003, "metric": "tokens"},
            "ElevenLabs": {"usage": 25000, "rate": 0.0003, "metric": "characters"},
            "Storage": {"usage": 150, "rate": 0.02, "metric": "GB/month"}
        }

    def get_cost_estimates(self) -> List[CostEstimate]:
        estimates = []
        for provider, data in self._mock_usage.items():
            cost = data["usage"] * data["rate"]
            estimates.append(CostEstimate(
                provider=provider,
                amount_usd=round(cost, 2),
                usage_metric=f"{data['usage']} {data['metric']}"
            ))
        return estimates
        
    def add_usage(self, provider: str, amount: int):
        if provider in self._mock_usage:
            self._mock_usage[provider]["usage"] += amount
