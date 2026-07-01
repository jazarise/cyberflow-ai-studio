import logging
import hmac
import hashlib
import json
import base64
from typing import Dict, Any, List
from ..models import WebhookConfig
from ..events import api_events, APIEvent, APIEventType

logger = logging.getLogger(__name__)

class WebhookManager:
    """Dispatches webhooks to registered 3rd-party endpoints."""
    
    def __init__(self):
        self.configs: List[WebhookConfig] = []
        
    def register_webhook(self, config: WebhookConfig):
        self.configs.append(config)
        logger.info(f"Registered webhook for {config.url}")

    def dispatch(self, event_name: str, payload: Dict[str, Any]):
        for config in self.configs:
            if event_name in config.events_subscribed:
                self._send_payload(config, event_name, payload)

    def _send_payload(self, config: WebhookConfig, event_name: str, payload: Dict[str, Any]):
        # 1. Sign the payload using HMAC SHA-256
        payload_str = json.dumps(payload)
        signature = hmac.new(
            config.secret.encode('utf-8'), 
            payload_str.encode('utf-8'), 
            hashlib.sha256
        ).hexdigest()
        
        headers = {
            "Content-Type": "application/json",
            "X-CyberFlow-Signature": f"sha256={signature}",
            "X-CyberFlow-Event": event_name
        }
        
        logger.info(f"Dispatching Webhook '{event_name}' to {config.url} with signature {signature[:8]}...")
        
        # Simulate network success
        success = True 
        
        if success:
            api_events.emit(APIEvent(event_type=APIEventType.WEBHOOK_DELIVERED, payload={"url": config.url}))
        else:
            api_events.emit(APIEvent(event_type=APIEventType.WEBHOOK_FAILED, payload={"url": config.url}))
