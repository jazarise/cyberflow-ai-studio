import sqlite3
import json
import uuid
import secrets
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config

class Organization(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    tier: str = "FREE"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    org_id: str
    email: str
    role: str = "VIEWER"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class APIKey(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    org_id: str
    key: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_used: Optional[datetime] = None

class Webhook(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    org_id: str
    url: str
    events: List[str]
    secret: str = Field(default_factory=lambda: secrets.token_hex(16))
    active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Plugin(BaseModel):
    id: str
    name: str
    version: str
    author: str
    description: str
    enabled: bool = False
    config: Dict[str, Any] = Field(default_factory=dict)

class EnterpriseRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS organizations (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    tier TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    org_id TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    role TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(org_id) REFERENCES organizations(id)
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS api_keys (
                    id TEXT PRIMARY KEY,
                    org_id TEXT NOT NULL,
                    key TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_used TEXT,
                    FOREIGN KEY(org_id) REFERENCES organizations(id)
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS webhooks (
                    id TEXT PRIMARY KEY,
                    org_id TEXT NOT NULL,
                    url TEXT NOT NULL,
                    events TEXT NOT NULL,
                    secret TEXT NOT NULL,
                    active BOOLEAN NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(org_id) REFERENCES organizations(id)
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS plugins (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    version TEXT NOT NULL,
                    author TEXT NOT NULL,
                    description TEXT NOT NULL,
                    enabled BOOLEAN NOT NULL,
                    config_json TEXT NOT NULL
                )
            ''')
            conn.commit()
            
            # Create a default org if none exists
            cursor = conn.execute('SELECT count(*) FROM organizations')
            if cursor.fetchone()[0] == 0:
                default_org = Organization(id="org_default", name="CyberFlow Default Org", tier="ENTERPRISE")
                self.create_organization(default_org)

    # --- Organizations ---
    def create_organization(self, org: Organization):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO organizations (id, name, tier, created_at)
                VALUES (?, ?, ?, ?)
            ''', (org.id, org.name, org.tier, org.created_at.isoformat()))
            conn.commit()

    def get_organization(self, org_id: str) -> Optional[Organization]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM organizations WHERE id = ?', (org_id,))
            row = cursor.fetchone()
            if row:
                return Organization(id=row[0], name=row[1], tier=row[2], created_at=datetime.fromisoformat(row[3]))
        return None
        
    def get_all_organizations(self) -> List[Organization]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM organizations')
            rows = cursor.fetchall()
            return [Organization(id=row[0], name=row[1], tier=row[2], created_at=datetime.fromisoformat(row[3])) for row in rows]

    # --- API Keys ---
    def create_api_key(self, api_key: APIKey):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO api_keys (id, org_id, key, name, created_at, last_used)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (api_key.id, api_key.org_id, api_key.key, api_key.name, api_key.created_at.isoformat(), None))
            conn.commit()

    def get_api_key(self, key: str) -> Optional[APIKey]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM api_keys WHERE key = ?', (key,))
            row = cursor.fetchone()
            if row:
                return APIKey(
                    id=row[0], org_id=row[1], key=row[2], name=row[3], 
                    created_at=datetime.fromisoformat(row[4]),
                    last_used=datetime.fromisoformat(row[5]) if row[5] else None
                )
        return None
        
    def update_api_key_usage(self, key: str):
        with self._get_conn() as conn:
            conn.execute('UPDATE api_keys SET last_used = ? WHERE key = ?', (datetime.utcnow().isoformat(), key))
            conn.commit()
            
    def get_all_api_keys(self) -> List[APIKey]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM api_keys')
            rows = cursor.fetchall()
            return [APIKey(
                    id=row[0], org_id=row[1], key=row[2], name=row[3], 
                    created_at=datetime.fromisoformat(row[4]),
                    last_used=datetime.fromisoformat(row[5]) if row[5] else None
                ) for row in rows]

    # --- Plugins ---
    def upsert_plugin(self, plugin: Plugin):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO plugins (id, name, version, author, description, enabled, config_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name=excluded.name,
                    version=excluded.version,
                    author=excluded.author,
                    description=excluded.description,
                    enabled=excluded.enabled,
                    config_json=excluded.config_json
            ''', (plugin.id, plugin.name, plugin.version, plugin.author, plugin.description, plugin.enabled, json.dumps(plugin.config)))
            conn.commit()
            
    def get_all_plugins(self) -> List[Plugin]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM plugins')
            rows = cursor.fetchall()
            return [Plugin(
                    id=row[0], name=row[1], version=row[2], author=row[3], 
                    description=row[4], enabled=bool(row[5]), config=json.loads(row[6])
                ) for row in rows]
                
    # --- Webhooks ---
    def create_webhook(self, webhook: Webhook):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO webhooks (id, org_id, url, events, secret, active, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (webhook.id, webhook.org_id, webhook.url, json.dumps(webhook.events), webhook.secret, webhook.active, webhook.created_at.isoformat()))
            conn.commit()
            
    def get_all_webhooks(self) -> List[Webhook]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM webhooks')
            rows = cursor.fetchall()
            return [Webhook(
                    id=row[0], org_id=row[1], url=row[2], events=json.loads(row[3]), 
                    secret=row[4], active=bool(row[5]), created_at=datetime.fromisoformat(row[6])
                ) for row in rows]
