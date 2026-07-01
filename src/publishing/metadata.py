import logging
from typing import Dict, Any
from .models import PublishMetadata

logger = logging.getLogger(__name__)

class MetadataGenerator:
    @staticmethod
    def generate(job_data: Dict[str, Any]) -> PublishMetadata:
        script = job_data.get("script", {})
        title = script.get("title", "Untitled Lesson")
        
        # Build description
        desc_lines = []
        desc_lines.append(f"Learn about {title} in under 60 seconds! 🚀")
        desc_lines.append("")
        desc_lines.append(script.get("hook", ""))
        desc_lines.append("")
        desc_lines.append("Subscribe for more tech tutorials.")
        
        description = "\n".join(desc_lines)
        
        # Build tags and hashtags
        raw_keywords = script.get("keywords", [])
        if not raw_keywords:
            raw_keywords = ["Tech", "Education", "Shorts"]
            
        tags = [k for k in raw_keywords]
        hashtags = [f"#{k.replace(' ', '')}" for k in raw_keywords]
        
        # Append standard hashtags
        hashtags.extend(["#CyberFlow", "#Learning"])
        
        return PublishMetadata(
            title=title,
            description=description,
            hashtags=hashtags,
            tags=tags,
            visibility="public"  # Default to public, can be parameterized later
        )
