from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import time

class MFAStatus(str, Enum):
    REQUIRED = "REQUIRED"
    OPTIONAL = "OPTIONAL"
    DISABLED = "DISABLED"

class TokenType(str, Enum):
    ACCESS = "ACCESS"
    REFRESH = "REFRESH"

class SecuritySeverity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class User(BaseModel):
    user_id: str
    username: str
    role: str
    mfa_enabled: bool = False
    attributes: Dict[str, Any] = Field(default_factory=dict)

class Session(BaseModel):
    session_id: str
    user_id: str
    created_at: float = Field(default_factory=time.time)
    expires_at: float
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    is_active: bool = True

class AuthToken(BaseModel):
    token: str
    token_type: TokenType
    expires_at: float

class SecurityPolicy(BaseModel):
    policy_id: str
    description: str
    roles_allowed: List[str]
    abac_rules: Dict[str, Any] = Field(default_factory=dict)
