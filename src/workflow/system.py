import os
import shutil
import psutil
from datetime import datetime
from typing import Dict, Any, List
from src.workflow.config import config
import sqlite3

class SystemOperations:
    def __init__(self, db_path: str = config.db_path):
        self.db_path = db_path
        self.backup_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(self.db_path))), "backups")
        os.makedirs(self.backup_dir, exist_ok=True)
        self.start_time = datetime.utcnow()

    def get_health(self) -> Dict[str, Any]:
        health = {
            "status": "healthy",
            "database": "unknown",
            "gemini": "unknown",
            "telegram": "unknown"
        }
        
        # Check DB
        try:
            with sqlite3.connect(self.db_path, timeout=5.0) as conn:
                conn.execute("SELECT 1")
            health["database"] = "ok"
        except Exception as e:
            health["database"] = f"error: {str(e)}"
            health["status"] = "degraded"
            
        # Check Gemini config
        gemini_key = os.environ.get("GEMINI_API_KEY")
        if gemini_key:
            health["gemini"] = "configured"
        else:
            health["gemini"] = "missing_key"
            health["status"] = "degraded"
            
        # Check Telegram config
        tg_token = os.environ.get("TELEGRAM_BOT_TOKEN")
        tg_chat = os.environ.get("TELEGRAM_CHAT_ID")
        if tg_token and tg_chat:
            health["telegram"] = "configured"
        else:
            health["telegram"] = "missing_config"
            
        return health

    def get_metrics(self) -> Dict[str, Any]:
        uptime_seconds = (datetime.utcnow() - self.start_time).total_seconds()
        
        # System metrics (isolated to the current process if possible, but psutil gives global usually unless restricted)
        process = psutil.Process(os.getpid())
        cpu_percent = process.cpu_percent(interval=0.1)
        mem_info = process.memory_info()
        memory_mb = mem_info.rss / (1024 * 1024)
        
        # DB Metrics
        total_jobs = 0
        published_jobs = 0
        try:
            with sqlite3.connect(self.db_path, timeout=5.0) as conn:
                cursor = conn.execute("SELECT count(*) FROM content_jobs")
                total_jobs = cursor.fetchone()[0]
                cursor = conn.execute("SELECT count(*) FROM content_jobs WHERE status = 'PUBLISHED'")
                published_jobs = cursor.fetchone()[0]
        except:
            pass
            
        return {
            "uptime_seconds": uptime_seconds,
            "cpu_percent": cpu_percent,
            "memory_mb": round(memory_mb, 2),
            "total_jobs": total_jobs,
            "published_jobs": published_jobs,
            "active_tasks": len(asyncio.all_tasks()) if 'asyncio' in globals() else 0 # Rough estimate
        }
        
    def create_backup(self) -> Dict[str, Any]:
        if not os.path.exists(self.db_path):
            return {"success": False, "error": "Database not found"}
            
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"workflow_{timestamp}.db"
        backup_path = os.path.join(self.backup_dir, backup_filename)
        
        try:
            # Safely backup SQLite using backup API
            source = sqlite3.connect(self.db_path)
            dest = sqlite3.connect(backup_path)
            with source, dest:
                source.backup(dest)
            dest.close()
            source.close()
            
            size_mb = os.path.getsize(backup_path) / (1024 * 1024)
            return {
                "success": True, 
                "filename": backup_filename, 
                "path": backup_path,
                "size_mb": round(size_mb, 2),
                "timestamp": timestamp
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_backups(self) -> List[Dict[str, Any]]:
        backups = []
        if os.path.exists(self.backup_dir):
            for file in os.listdir(self.backup_dir):
                if file.endswith(".db"):
                    filepath = os.path.join(self.backup_dir, file)
                    stats = os.stat(filepath)
                    backups.append({
                        "filename": file,
                        "size_mb": round(stats.st_size / (1024 * 1024), 2),
                        "created_at": datetime.fromtimestamp(stats.st_ctime).isoformat()
                    })
        # Sort newest first
        backups.sort(key=lambda x: x["created_at"], reverse=True)
        return backups
