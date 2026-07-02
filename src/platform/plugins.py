from typing import Dict, Any, List, Callable
import logging

logger = logging.getLogger(__name__)

class PluginRegistry:
    """Manages the registration and execution of third-party plugins."""
    
    _plugins = {}
    _commands = {}
    _workflow_steps = {}
    
    @classmethod
    def register_plugin(cls, plugin_id: str, name: str, version: str):
        if plugin_id in cls._plugins:
            logger.warning(f"Plugin {plugin_id} is already registered.")
            return
            
        cls._plugins[plugin_id] = {
            "name": name,
            "version": version,
            "enabled": True
        }
        logger.info(f"Registered plugin: {name} v{version}")
        
    @classmethod
    def register_command(cls, plugin_id: str, command_name: str, handler: Callable):
        if plugin_id not in cls._plugins:
            raise ValueError(f"Plugin {plugin_id} not registered.")
        cls._commands[command_name] = {"plugin_id": plugin_id, "handler": handler}
        
    @classmethod
    def register_workflow_step(cls, plugin_id: str, step_name: str, handler: Callable):
        if plugin_id not in cls._plugins:
            raise ValueError(f"Plugin {plugin_id} not registered.")
        cls._workflow_steps[step_name] = {"plugin_id": plugin_id, "handler": handler}
        
    @classmethod
    def execute_command(cls, command_name: str, **kwargs) -> Any:
        command = cls._commands.get(command_name)
        if not command:
            raise ValueError(f"Command '{command_name}' not found.")
            
        plugin_id = command["plugin_id"]
        if not cls._plugins[plugin_id].get("enabled", False):
            raise PermissionError(f"Plugin {plugin_id} is disabled.")
            
        return command["handler"](**kwargs)
        
    @classmethod
    def get_registered_plugins(cls) -> List[Dict[str, Any]]:
        return [{"id": k, **v} for k, v in cls._plugins.items()]
