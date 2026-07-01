from .runtime import PlatformRuntime
from .environment import EnvironmentValidator
from .startup import StartupSequence
from .events import platform_events, PlatformEvent, PlatformEventType
from .models import PlatformState

class PlatformBootstrap:
    """The main entrypoint that initializes the CyberFlow platform."""
    
    def __init__(self):
        self.runtime = PlatformRuntime()
        self.validator = EnvironmentValidator()
        self.sequence = StartupSequence()
        self.state = PlatformState.INITIALIZING
        
    def start(self) -> bool:
        platform_events.emit(PlatformEvent(event_type=PlatformEventType.PLATFORM_STARTING))
        
        if not self.validator.validate():
            self._fail()
            return False
            
        # We assume the user has added steps to the sequence
        if not self.sequence.execute():
            self._fail()
            return False
            
        self.state = PlatformState.READY
        platform_events.emit(PlatformEvent(event_type=PlatformEventType.PLATFORM_READY))
        return True
        
    def _fail(self):
        self.state = PlatformState.FAILED
        platform_events.emit(PlatformEvent(event_type=PlatformEventType.STARTUP_FAILED))
