import logging
from .gateway import APIGateway
from .rest.router import RESTRouter
from .graphql.schema import GraphQLSchema
from .websocket.manager import WebSocketManager
from .webhooks.manager import WebhookManager
from .openapi import OpenAPIGenerator
from .sdk.generator import SDKGenerator
from .rate_limit import RateLimiter
from .idempotency import IdempotencyStore
from .marketplace import MarketplaceRegistry
from .integrations import IntegrationManager

logger = logging.getLogger(__name__)

class ApiPlatformManager:
    """The grand orchestrator of the API ecosystem."""
    
    def __init__(self):
        self.gateway = APIGateway()
        self.rest_router = RESTRouter()
        self.graphql = GraphQLSchema()
        self.websockets = WebSocketManager()
        self.webhooks = WebhookManager()
        self.openapi = OpenAPIGenerator()
        self.sdk = SDKGenerator()
        
        # Reliability & Ecosystem (Sprint 3.8 additions)
        self.rate_limiter = RateLimiter()
        self.idempotency = IdempotencyStore()
        self.marketplace = MarketplaceRegistry()
        self.integrations = IntegrationManager(self.marketplace)
        
        logger.info("Enterprise API Platform Initialized.")
        
    # In a real environment, this class would start up the ASGI server (Uvicorn)
    # and map the routers to the app.
