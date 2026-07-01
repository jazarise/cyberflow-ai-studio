from .events import pcec_events, PCECEvent, PCECEventType

class VersioningManager:
    """Tags the platform release."""
    
    def tag_release(self, version: str, is_lts: bool):
        pcec_events.emit(PCECEvent(
            event_type=PCECEventType.VERSION_1_RELEASED,
            version=version,
            payload={"lts": is_lts, "tag": f"CyberFlow AI Studio {version} Enterprise"}
        ))
