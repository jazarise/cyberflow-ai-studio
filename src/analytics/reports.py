from .models import TrendReport, OptimizationFeedback
from typing import List, Dict

class ReportGenerator:
    @staticmethod
    def generate_markdown_report(report: TrendReport) -> str:
        md = f"""# Weekly Analytics Report

**Videos Analyzed**: {report.total_videos_analyzed}
**Baseline Median Views**: {report.average_views:.1f}
**Best Performing Domain**: {report.top_domain}
**Top Tags**: {", ".join(report.top_tags)}

## AI Optimization Feedback Generated
"""
        for rec in report.recommendations:
            md += f"- **Instruction**: {rec.instruction}\n"
            md += f"  - *Context*: {rec.context}\n"
            
        return md
