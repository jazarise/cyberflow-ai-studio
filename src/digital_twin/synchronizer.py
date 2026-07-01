import logging
from typing import Dict, Any
from .models import PlatformStateSnapshot, ComponentState, ResourceDefinition
from .events import twin_events, TwinEvent, TwinEventType

logger = logging.getLogger(__name__)

class StateSynchronizer:
    """Pulls state from production metrics and updates the Digital Twin."""
    
    def __init__(self, twin_instance):
        self.twin = twin_instance

    def synchronize(self, mode: str = "real-time"):
        """Fetches current production state and updates the twin."""
        logger.info(f"Synchronizing Digital Twin state (Mode: {mode})...")
        
        try:
            # MOCK LOGIC: Pulling from EventBus, Dispatcher, Metrics, etc.
            components = {
                "api_server_1": ComponentState(
                    component_id="api_server_1",
                    component_type="api",
                    capacity=ResourceDefinition(cpu_cores=4, memory_gb=16),
                    utilization_pct=45.0,
                    metrics={"requests_per_sec": 120}
                ),
                "render_worker_pool": ComponentState(
                    component_id="render_worker_pool",
                    component_type="worker",
                    capacity=ResourceDefinition(gpu_count=4),
                    utilization_pct=90.0,
                    metrics={"queue_depth": 150}
                ),
                "core_db": ComponentState(
                    component_id="core_db",
                    component_type="database",
                    capacity=ResourceDefinition(cpu_cores=16, memory_gb=64),
                    utilization_pct=60.0
                )
            }
            
            global_metrics = {
                "active_users": 450,
                "total_daily_cost": 220.0
            }
            
            snapshot = PlatformStateSnapshot(
                version=0, # Will be set by twin
                components=components,
                global_metrics=global_metrics
            )
            
            self.twin.update_state(snapshot)
            
            twin_events.emit(TwinEvent(
                event_type=TwinEventType.TWIN_SYNC_COMPLETED,
                payload={"snapshot_id": snapshot.snapshot_id, "mode": mode}
            ))
            
        except Exception as e:
            logger.error(f"Synchronization failed: {e}")
            twin_events.emit(TwinEvent(
                event_type=TwinEventType.SYNC_FAILED,
                payload={"error": str(e)}
            ))
