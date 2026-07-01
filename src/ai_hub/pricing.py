from src.ai_hub.models import ModelMetadata

class PricingEngine:
    def estimate_cost(self, model: ModelMetadata, prompt_length_chars: int, max_tokens: int) -> float:
        """Estimates the cost of a request for a specific model."""
        # Very rough approximation: 1 token = ~4 chars
        estimated_prompt_tokens = prompt_length_chars / 4.0
        
        cost_prompt = (estimated_prompt_tokens / 1000.0) * model.cost_per_1k_prompt_tokens
        cost_completion = (max_tokens / 1000.0) * model.cost_per_1k_completion_tokens
        
        return cost_prompt + cost_completion
