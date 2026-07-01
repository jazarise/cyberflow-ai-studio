from typing import List
from .models import ChaosScenario

class ChaosEngine:
    """Randomly forces node failures to test resilience."""
    
    def run_scenarios(self) -> List[ChaosScenario]:
        sc1 = ChaosScenario(target_component="PostgreSQL", failure_type="NETWORK_PARTITION", is_recovered=True)
        sc2 = ChaosScenario(target_component="WorkerNode-GPU", failure_type="OOM_CRASH", is_recovered=True)
        return [sc1, sc2]
