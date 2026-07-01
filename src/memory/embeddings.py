from typing import List

class EmbeddingsGenerator:
    """Mocks embedding generation (returns dummy vectors)."""
    
    def generate(self, text: str) -> List[float]:
        # Return a simple mock vector based on string length to simulate determinism
        return [float(len(text)), 1.0, 0.5]
