from .runtime import PlatformRuntime
from .health import HealthProber
from .models import DiagnosticReport, PlatformState, SubsystemStatus
from .events import platform_events, PlatformEvent, PlatformEventType

class DiagnosticsManager:
    """Aggregates health across all subsystems."""
    
    def __init__(self, runtime: PlatformRuntime, prober: HealthProber):
        self.runtime = runtime
        self.prober = prober
        
    def run_diagnostics(self) -> DiagnosticReport:
        subsystem_healths = {}
        issues = []
        
        for name in self.runtime.subsystems.keys():
            status = self.prober.ping(name)
            subsystem_healths[name] = status
            if status != SubsystemStatus.HEALTHY:
                issues.append(f"{name} is {status.value}")
                
        state = PlatformState.READY if not issues else PlatformState.DEGRADED
        
        report = DiagnosticReport(
            platform_state=state,
            subsystems=subsystem_healths,
            issues=issues
        )
        
        platform_events.emit(PlatformEvent(
            event_type=PlatformEventType.DIAGNOSTICS_COMPLETED,
            payload={"issues_count": len(issues)}
        ))
        
        return report
