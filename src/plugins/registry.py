import logging
from typing import Dict, List, Optional
from .models import Capability
from .interfaces import BasePlugin

logger = logging.getLogger(__name__)

class PluginRegistry:
    def __init__(self):
        # Maps (Capability, PlatformName) -> Plugin Instance
        # e.g., (Capability.PUBLISHER, "youtube") -> YouTubePublisher()
        self._providers: Dict[tuple, BasePlugin] = {}
        # Keep track of all loaded plugins by ID
        self._plugins_by_id: Dict[str, BasePlugin] = {}
        
    def register(self, plugin_id: str, capabilities: List[Capability], platform_name: str, instance: BasePlugin):
        self._plugins_by_id[plugin_id] = instance
        for cap in capabilities:
            key = (cap, platform_name)
            if key in self._providers:
                logger.warning(f"Overwriting existing provider for {key}")
            self._providers[key] = instance
            logger.debug(f"Registered plugin {plugin_id} for capability {cap.value} ({platform_name})")
            
    def get_provider(self, capability: Capability, platform_name: str) -> Optional[BasePlugin]:
        return self._providers.get((capability, platform_name))
        
    def get_all(self) -> List[BasePlugin]:
        return list(self._plugins_by_id.values())
