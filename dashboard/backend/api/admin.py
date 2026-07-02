from fastapi import APIRouter
from src.platform.db import EnterpriseRepository, APIKey
from src.platform.plugins import PluginRegistry
from pydantic import BaseModel

router = APIRouter()
repo = EnterpriseRepository()

class CreateAPIKeyRequest(BaseModel):
    name: str

@router.get("/orgs")
async def get_orgs():
    return {"organizations": [o.dict() for o in repo.get_all_organizations()]}

@router.get("/apikeys")
async def get_api_keys():
    return {"api_keys": [k.dict() for k in repo.get_all_api_keys()]}
    
@router.post("/apikeys")
async def create_api_key(req: CreateAPIKeyRequest):
    orgs = repo.get_all_organizations()
    if not orgs:
        return {"error": "No orgs found"}
    default_org = orgs[0].id
    
    key = APIKey(org_id=default_org, name=req.name)
    repo.create_api_key(key)
    return {"message": "Key created", "key": key.dict()}

@router.get("/webhooks")
async def get_webhooks():
    return {"webhooks": [w.dict() for w in repo.get_all_webhooks()]}

@router.get("/plugins")
async def get_plugins():
    # Mix db plugins with registry plugins
    registry_plugins = PluginRegistry.get_registered_plugins()
    db_plugins = [p.dict() for p in repo.get_all_plugins()]
    
    # Just return registry for now as mock
    return {"plugins": registry_plugins}
