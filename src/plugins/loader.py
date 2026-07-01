import os
import sys
import yaml
import logging
import importlib.util
from .models import PluginManifest
from .validator import PluginValidator
from .interfaces import BasePlugin

logger = logging.getLogger(__name__)

class PluginLoader:
    @staticmethod
    def load_from_directory(plugins_dir: str) -> List[tuple[PluginManifest, BasePlugin]]:
        loaded = []
        if not os.path.exists(plugins_dir):
            return loaded
            
        for root, dirs, files in os.walk(plugins_dir):
            if "manifest.yaml" in files:
                manifest_path = os.path.join(root, "manifest.yaml")
                try:
                    with open(manifest_path, 'r') as f:
                        data = yaml.safe_load(f)
                        
                    if not PluginValidator.validate_manifest(data):
                        continue
                        
                    manifest = PluginManifest(**data)
                    
                    # Dynamically import the entry point
                    entry_path = os.path.join(root, manifest.entry_point)
                    if not os.path.exists(entry_path):
                        logger.error(f"Entry point {manifest.entry_point} not found for {manifest.plugin_id}")
                        continue
                        
                    module_name = f"cyberflow_plugins.{manifest.plugin_id}"
                    spec = importlib.util.spec_from_file_location(module_name, entry_path)
                    module = importlib.util.module_from_spec(spec)
                    sys.modules[module_name] = module
                    spec.loader.exec_module(module)
                    
                    # Get the class and instantiate it
                    plugin_class = getattr(module, manifest.class_name)
                    instance = plugin_class(config={}) # In a real app, config comes from BrandManager
                    
                    loaded.append((manifest, instance))
                except Exception as e:
                    logger.error(f"Failed to load plugin at {root}: {e}")
                    
        return loaded
