import logging
from typing import Optional
from .registry import PluginRegistry
from .loader import PluginLoader
from .events import global_event_bus
from .models import Capability

logger = logging.getLogger(__name__)

class PluginManager:
    def __init__(self, plugins_dir: str = "plugins"):
        self.plugins_dir = plugins_dir
        self.registry = PluginRegistry()
        self.event_bus = global_event_bus
        
    def discover_and_load(self):
        logger.info(f"Discovering plugins in {self.plugins_dir}...")
        plugins = PluginLoader.load_from_directory(self.plugins_dir)
        
        for manifest, instance in plugins:
            try:
                instance.initialize()
                platform = manifest.platform_name or manifest.plugin_id
                self.registry.register(
                    plugin_id=manifest.plugin_id,
                    capabilities=manifest.capabilities,
                    platform_name=platform,
                    instance=instance
                )
            except Exception as e:
                logger.error(f"Failed to initialize plugin {manifest.plugin_id}: {e}")
                
        logger.info(f"Successfully loaded {len(self.registry._plugins_by_id)} plugins.")
        
    def get_provider(self, capability: Capability, platform_name: str):
        provider = self.registry.get_provider(capability, platform_name)
        if not provider:
            logger.warning(f"No provider found for capability {capability.value} on {platform_name}")
        return provider
        
    def shutdown_all(self):
        for plugin in self.registry.get_all():
            try:
                plugin.shutdown()
            except Exception as e:
                logger.error(f"Error shutting down plugin: {e}")
