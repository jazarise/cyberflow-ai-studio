from typing import Dict, List
from pydantic import BaseModel

class IntegrationDef(BaseModel):
    id: str
    name: str
    category: str # "Productivity", "Storage", "Development"
    required_scopes: List[str]

class MarketplaceRegistry:
    """Catalog of supported third-party integrations."""
    
    def __init__(self):
        self.integrations: Dict[str, IntegrationDef] = {
            "slack": IntegrationDef(id="slack", name="Slack", category="Productivity", required_scopes=["chat:write"]),
            "github": IntegrationDef(id="github", name="GitHub", category="Development", required_scopes=["repo"]),
            "s3": IntegrationDef(id="s3", name="Amazon S3", category="Storage", required_scopes=["s3:PutObject"]),
        }
        
    def list_available(self) -> List[IntegrationDef]:
        return list(self.integrations.values())
        
    def get(self, integration_id: str) -> IntegrationDef:
        return self.integrations.get(integration_id)
