import os
from .models import OptimizationVersion, Scorecard

class ReportGenerator:
    @staticmethod
    def generate_scorecard(version: OptimizationVersion, current_metrics: dict) -> Scorecard:
        # Mock calculating deltas
        results = {
            "average_watch_time": "+18%",
            "completion_rate": "+11%",
            "manual_review_edits": "-22%"
        }
        
        changes = [f"✓ {r.description}" for r in version.rules]
        
        return Scorecard(
            version=version.version,
            changes=changes,
            results=results,
            recommendation="Keep these changes."
        )
        
    @staticmethod
    def export_scorecard_md(scorecard: Scorecard, filepath: str):
        lines = [
            f"# Optimization History",
            f"\n## Version {scorecard.version}",
            f"\n### Changes:"
        ]
        lines.extend(scorecard.changes)
        
        lines.append("\n### Results (Last 30 Videos):")
        for k, v in scorecard.results.items():
            lines.append(f"{v} {k.replace('_', ' ')}")
            
        lines.append(f"\n### Recommendation:")
        lines.append(scorecard.recommendation)
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines))
