import sqlite3
import json
import uuid
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from src.workflow.config import config

class AgentModel(BaseModel):
    id: str
    name: str
    role: str
    capabilities: List[str]
    status: str = "IDLE"
    priority: int = 0
    version: str = "1.0"
    health: str = "HEALTHY"
    average_runtime: float = 0.0
    success_rate: float = 100.0

class WorkflowRun(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    template_name: str
    status: str = "PENDING"  # PENDING, RUNNING, PAUSED, COMPLETED, FAILED
    context: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class WorkflowStep(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    workflow_id: str
    agent_name: str
    step_order: int
    status: str = "PENDING"  # PENDING, RUNNING, COMPLETED, FAILED
    input_data: Dict[str, Any] = Field(default_factory=dict)
    output_data: Dict[str, Any] = Field(default_factory=dict)
    retry_count: int = 0
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class ExecutionLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    workflow_id: str
    step_id: Optional[str] = None
    agent_name: Optional[str] = None
    level: str = "INFO"
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AgentRepository:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self):
        return sqlite3.connect(self.db_path, timeout=30.0)

    def _init_db(self):
        with self._get_conn() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS agents (
                    id TEXT PRIMARY KEY,
                    name TEXT UNIQUE NOT NULL,
                    role TEXT NOT NULL,
                    capabilities TEXT NOT NULL,
                    status TEXT NOT NULL,
                    priority INTEGER NOT NULL,
                    version TEXT NOT NULL,
                    health TEXT NOT NULL,
                    average_runtime REAL NOT NULL,
                    success_rate REAL NOT NULL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS workflow_runs (
                    id TEXT PRIMARY KEY,
                    template_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    context_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS workflow_steps (
                    id TEXT PRIMARY KEY,
                    workflow_id TEXT NOT NULL,
                    agent_name TEXT NOT NULL,
                    step_order INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    input_data_json TEXT NOT NULL,
                    output_data_json TEXT NOT NULL,
                    retry_count INTEGER NOT NULL,
                    error_message TEXT,
                    started_at TEXT,
                    completed_at TEXT,
                    FOREIGN KEY(workflow_id) REFERENCES workflow_runs(id)
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS execution_logs (
                    id TEXT PRIMARY KEY,
                    workflow_id TEXT NOT NULL,
                    step_id TEXT,
                    agent_name TEXT,
                    level TEXT NOT NULL,
                    message TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            ''')
            conn.commit()

    # --- Agents ---
    def register_agent(self, agent: AgentModel):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO agents 
                (id, name, role, capabilities, status, priority, version, health, average_runtime, success_rate) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    role=excluded.role,
                    capabilities=excluded.capabilities,
                    status=excluded.status,
                    health=excluded.health
            ''', (
                agent.id, agent.name, agent.role, json.dumps(agent.capabilities),
                agent.status, agent.priority, agent.version, agent.health,
                agent.average_runtime, agent.success_rate
            ))
            conn.commit()

    def get_all_agents(self) -> List[AgentModel]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM agents')
            rows = cursor.fetchall()
            return [
                AgentModel(
                    id=row[0], name=row[1], role=row[2], 
                    capabilities=json.loads(row[3]), status=row[4], 
                    priority=row[5], version=row[6], health=row[7], 
                    average_runtime=row[8], success_rate=row[9]
                ) for row in rows
            ]
            
    def update_agent_status(self, name: str, status: str):
        with self._get_conn() as conn:
            conn.execute('UPDATE agents SET status = ? WHERE name = ?', (status, name))
            conn.commit()

    # --- Workflows ---
    def create_workflow_run(self, run: WorkflowRun):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO workflow_runs (id, template_name, status, context_json, created_at, updated_at) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                run.id, run.template_name, run.status, json.dumps(run.context),
                run.created_at.isoformat(), run.updated_at.isoformat()
            ))
            conn.commit()

    def get_workflow_run(self, run_id: str) -> Optional[WorkflowRun]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM workflow_runs WHERE id = ?', (run_id,))
            row = cursor.fetchone()
            if row:
                return WorkflowRun(
                    id=row[0], template_name=row[1], status=row[2],
                    context=json.loads(row[3]), created_at=datetime.fromisoformat(row[4]),
                    updated_at=datetime.fromisoformat(row[5])
                )
        return None
        
    def get_all_workflow_runs(self) -> List[WorkflowRun]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM workflow_runs ORDER BY created_at DESC')
            rows = cursor.fetchall()
            return [
                WorkflowRun(
                    id=row[0], template_name=row[1], status=row[2],
                    context=json.loads(row[3]), created_at=datetime.fromisoformat(row[4]),
                    updated_at=datetime.fromisoformat(row[5])
                ) for row in rows
            ]

    def update_workflow_run(self, run_id: str, status: str, context: Optional[Dict] = None):
        with self._get_conn() as conn:
            now = datetime.utcnow().isoformat()
            if context is not None:
                conn.execute('UPDATE workflow_runs SET status = ?, context_json = ?, updated_at = ? WHERE id = ?', 
                             (status, json.dumps(context), now, run_id))
            else:
                conn.execute('UPDATE workflow_runs SET status = ?, updated_at = ? WHERE id = ?', 
                             (status, now, run_id))
            conn.commit()

    # --- Steps ---
    def create_workflow_step(self, step: WorkflowStep):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO workflow_steps 
                (id, workflow_id, agent_name, step_order, status, input_data_json, output_data_json, retry_count, error_message, started_at, completed_at) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                step.id, step.workflow_id, step.agent_name, step.step_order, step.status,
                json.dumps(step.input_data), json.dumps(step.output_data), step.retry_count,
                step.error_message, 
                step.started_at.isoformat() if step.started_at else None,
                step.completed_at.isoformat() if step.completed_at else None
            ))
            conn.commit()

    def get_workflow_steps(self, workflow_id: str) -> List[WorkflowStep]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM workflow_steps WHERE workflow_id = ? ORDER BY step_order ASC', (workflow_id,))
            rows = cursor.fetchall()
            return [
                WorkflowStep(
                    id=row[0], workflow_id=row[1], agent_name=row[2], step_order=row[3], status=row[4],
                    input_data=json.loads(row[5]), output_data=json.loads(row[6]), retry_count=row[7],
                    error_message=row[8],
                    started_at=datetime.fromisoformat(row[9]) if row[9] else None,
                    completed_at=datetime.fromisoformat(row[10]) if row[10] else None
                ) for row in rows
            ]
            
    def update_workflow_step(self, step_id: str, status: str, output_data: Optional[Dict] = None, error_message: Optional[str] = None, increment_retry: bool = False):
        with self._get_conn() as conn:
            now = datetime.utcnow().isoformat()
            
            updates = ["status = ?"]
            params = [status]
            
            if status == "RUNNING":
                updates.append("started_at = ?")
                params.append(now)
            elif status in ["COMPLETED", "FAILED"]:
                updates.append("completed_at = ?")
                params.append(now)
                
            if output_data is not None:
                updates.append("output_data_json = ?")
                params.append(json.dumps(output_data))
                
            if error_message is not None:
                updates.append("error_message = ?")
                params.append(error_message)
                
            if increment_retry:
                updates.append("retry_count = retry_count + 1")
                
            params.append(step_id)
            
            query = f"UPDATE workflow_steps SET {', '.join(updates)} WHERE id = ?"
            conn.execute(query, tuple(params))
            conn.commit()

    # --- Logs ---
    def add_log(self, log: ExecutionLog):
        with self._get_conn() as conn:
            conn.execute('''
                INSERT INTO execution_logs (id, workflow_id, step_id, agent_name, level, message, timestamp) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                log.id, log.workflow_id, log.step_id, log.agent_name, 
                log.level, log.message, log.timestamp.isoformat()
            ))
            conn.commit()
            
    def get_logs(self, workflow_id: str) -> List[ExecutionLog]:
        with self._get_conn() as conn:
            cursor = conn.execute('SELECT * FROM execution_logs WHERE workflow_id = ? ORDER BY timestamp ASC', (workflow_id,))
            rows = cursor.fetchall()
            return [
                ExecutionLog(
                    id=row[0], workflow_id=row[1], step_id=row[2], agent_name=row[3],
                    level=row[4], message=row[5], timestamp=datetime.fromisoformat(row[6])
                ) for row in rows
            ]
