from typing import List, Optional
from src.ai_hub.models import ModelMetadata, AIRequest

class RoutingPolicy:
    """Core logic to score and rank available models for a request."""
    
    def score_models(self, request: AIRequest, candidates: List[ModelMetadata]) -> List[ModelMetadata]:
        """Returns models sorted by score (highest first)."""
        scored = []
        
        for model in candidates:
            score = 100.0
            
            # Penalize cost if budget is a concern (simple heuristic)
            if request.budget_usd and model.cost_per_1k_completion_tokens > 0:
                # Higher cost -> lower score
                score -= (model.cost_per_1k_completion_tokens * 1000)
                
            # Penalize latency
            if request.latency_target_ms and model.base_latency_ms > request.latency_target_ms:
                score -= 50.0 # Heavy penalty for exceeding latency targets
                
            # Bonus for exact preferred model
            if request.preferred_model and model.model_id == request.preferred_model:
                score += 200.0
                
            scored.append((score, model))
            
        # Sort descending by score
        scored.sort(key=lambda x: x[0], reverse=True)
        return [m[1] for m in scored]
