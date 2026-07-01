import time
import json
import base64
import hmac
import hashlib
from typing import Dict, Any, Optional

class JWTManager:
    """A mock implementation of JWT encoding/decoding for the MVP."""
    def __init__(self, secret_key: str = "super_secret_mvp_key"):
        self.secret_key = secret_key.encode('utf-8')

    def encode(self, payload: Dict[str, Any], expires_in_seconds: int = 3600) -> str:
        payload["exp"] = time.time() + expires_in_seconds
        
        header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()).decode().rstrip("=")
        body = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
        
        signature_input = f"{header}.{body}".encode('utf-8')
        signature = hmac.new(self.secret_key, signature_input, hashlib.sha256).digest()
        signature_b64 = base64.urlsafe_b64encode(signature).decode().rstrip("=")
        
        return f"{header}.{body}.{signature_b64}"

    def decode(self, token: str) -> Optional[Dict[str, Any]]:
        try:
            header, body, signature = token.split(".")
            
            # Verify signature
            signature_input = f"{header}.{body}".encode('utf-8')
            expected_signature = hmac.new(self.secret_key, signature_input, hashlib.sha256).digest()
            expected_b64 = base64.urlsafe_b64encode(expected_signature).decode().rstrip("=")
            
            if not hmac.compare_digest(signature, expected_b64):
                return None
                
            # Pad and decode
            body_padded = body + "=" * ((4 - len(body) % 4) % 4)
            payload = json.loads(base64.urlsafe_b64decode(body_padded).decode())
            
            if payload.get("exp", 0) < time.time():
                return None # Expired
                
            return payload
        except Exception:
            return None
