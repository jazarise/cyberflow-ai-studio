import shutil
import sqlite3
from src.config.secrets import secrets
from src.config.settings import settings

class DiagnosticEngine:
    @staticmethod
    def check_health() -> dict:
        """Returns a dict with subsystem health statuses."""
        health = {
            "status": "healthy",
            "database": "unknown",
            "ffmpeg": "unknown",
            "gemini_api": "unknown",
        }
        
        # Check DB
        try:
            with sqlite3.connect(settings.database_path) as conn:
                conn.execute("SELECT 1")
            health["database"] = "ok"
        except Exception:
            health["database"] = "unreachable"
            health["status"] = "unhealthy"
            
        # Check FFmpeg
        if shutil.which("ffmpeg"):
            health["ffmpeg"] = "ok"
        else:
            health["ffmpeg"] = "missing"
            health["status"] = "unhealthy"
            
        # Check Gemini API Key configuration
        if secrets.gemini_api_key.get_secret_value():
            health["gemini_api"] = "configured"
        else:
            health["gemini_api"] = "missing"
            health["status"] = "unhealthy"
            
        return health
