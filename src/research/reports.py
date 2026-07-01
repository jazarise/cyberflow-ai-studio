import os
from datetime import datetime
from .models import ResearchReport

class ReportGenerator:
    @staticmethod
    def generate_markdown(report: ResearchReport, output_dir: str = "reports"):
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        filename = f"research_{report.domain}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = os.path.join(output_dir, filename)
        
        lines = [
            f"# Research Report: {report.domain}",
            f"Generated: {report.timestamp}\n",
            "## Recommendations"
        ]
        
        for idx, rec in enumerate(report.recommendations, 1):
            lines.extend([
                f"### {idx}. {rec.suggested_title}",
                f"**Reason:** {rec.reason}",
                f"**Prerequisites:** {', '.join(rec.suggested_prerequisites)}",
                f"**Confidence:** {rec.topic.confidence_score}",
                "\n**Sources:**"
            ])
            for sig in rec.topic.signals:
                lines.append(f"- [{sig.title}]({sig.link}) ({sig.source_name})")
            lines.append("\n---\n")
            
        with open(filepath, 'w') as f:
            f.write("\n".join(lines))
            
        return filepath
