import os

class WorkflowConfig:
    def __init__(self):
        self.db_path = os.environ.get("WORKFLOW_DB_PATH", "workflow.db")

config = WorkflowConfig()
