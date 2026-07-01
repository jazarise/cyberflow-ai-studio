from .catalog import DataCatalog
from .access import AccessControl

class GovernanceEngine:
    """Central entry point for dataset policy enforcement."""
    
    def __init__(self, catalog: DataCatalog, access: AccessControl):
        self.catalog = catalog
        self.access = access
