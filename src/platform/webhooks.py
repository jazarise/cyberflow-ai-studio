import urllib.request
import json
import hmac
import hashlib
import time
import logging
import threading
from typing import Dict, Any, List
from src.workflow.events import event_bus
from src.workflow.models import Event, EventType
from src.platform.db import EnterpriseRepository

logger = logging.getLogger(__name__)

class WebhookDispatcher:
    def __init__(self, repo: EnterpriseRepository = None):
        self.repo = repo or EnterpriseRepository()
        self._setup_listeners()
        
    def _setup_listeners(self):
        # We hook into the global event bus
        # Every time an event fires, we check if any webhooks are subscribed
        event_bus.subscribe(EventType.WORKFLOW_COMPLETED, self._handle_event)
        event_bus.subscribe(EventType.WORKFLOW_FAILED, self._handle_event)
        event_bus.subscribe(EventType.VIDEO_RENDERED, self._handle_event)
        event_bus.subscribe(EventType.PUBLISH_SUCCEEDED, self._handle_event)
        event_bus.subscribe(EventType.PUBLISH_FAILED, self._handle_event)
        
    def _handle_event(self, event: Event):
        webhooks = self.repo.get_all_webhooks()
        event_name = event.event_type.value
        
        for hook in webhooks:
            if hook.active and (event_name in hook.events or "*" in hook.events):
                # Dispatch in background
                threading.Thread(target=self._dispatch_with_retry, args=(hook, event)).start()
                
    def _dispatch_with_retry(self, hook, event: Event):
        payload = json.dumps({
            "event": event.event_type.value,
            "job_id": event.job_id,
            "data": event.payload,
            "timestamp": event.timestamp.isoformat()
        }).encode('utf-8')
        
        # Sign the payload
        signature = hmac.new(hook.secret.encode('utf-8'), payload, hashlib.sha256).hexdigest()
        
        req = urllib.request.Request(hook.url, data=payload, headers={
            'Content-Type': 'application/json',
            'X-CyberFlow-Signature': signature,
            'X-CyberFlow-Event': event.event_type.value
        })
        
        max_retries = 3
        for attempt in range(max_retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=10.0) as response:
                    if 200 <= response.getcode() < 300:
                        logger.info(f"Successfully dispatched webhook to {hook.url}")
                        return
            except Exception as e:
                logger.warning(f"Webhook delivery failed for {hook.url}: {e}")
                
            if attempt < max_retries:
                # Exponential backoff
                sleep_time = 2 ** attempt
                time.sleep(sleep_time)
                
        logger.error(f"Webhook delivery permanently failed for {hook.url} after {max_retries} retries.")

# Global instance
webhook_dispatcher = WebhookDispatcher()
