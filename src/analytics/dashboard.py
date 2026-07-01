import sqlite3
from typing import List, Dict, Any
from src.workflow.config import config

def fetch_all(query: str, db_path: str = config.db_path) -> List[Dict[str, Any]]:
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(query)
        cols = [desc[0] for desc in cursor.description]
        return [dict(zip(cols, row)) for row in cursor.fetchall()]

def run_dashboard():
    print("=" * 60)
    print("   CYBERFLOW AI STUDIO - PERFORMANCE DASHBOARD")
    print("=" * 60)
    
    from src.analytics.storage import AnalyticsRepository
    AnalyticsRepository() # Initializes tables
    
    metrics = fetch_all("SELECT * FROM video_metrics ORDER BY collected_at DESC LIMIT 10")
    if not metrics:
        print("No analytics data available.")
    else:
        print("\n[ Recent Video Metrics ]")
        for m in metrics:
            print(f"- Job {m['job_id'][:8]} | {m['platform'].upper()} | Views: {m['views']} | Retention: {m['retention_percentage']}%")
            
    recs = fetch_all("SELECT * FROM recommendations ORDER BY created_at DESC LIMIT 10")
    if not recs:
        print("\nNo learning recommendations available.")
    else:
        print("\n[ AI Learning Recommendations ]")
        for r in recs:
            print(f"- [{r['category']}] {r['instruction']} (Confidence: {r['confidence'] * 100:.1f}%)")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    run_dashboard()
