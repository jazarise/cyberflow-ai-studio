class PlatformRuntime:
    """Holds active references to initialized subsystems."""
    
    def __init__(self):
        self.subsystems = {}
        
    def register(self, name: str, instance):
        self.subsystems[name] = instance
        
    def get(self, name: str):
        return self.subsystems.get(name)
