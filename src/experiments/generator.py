import uuid
from typing import List, Dict, Any
from .models import ExperimentConfig, Variant
import logging

logger = logging.getLogger(__name__)

class VariantGenerator:
    def __init__(self):
        pass

    def generate(self, config: ExperimentConfig, job_data: Dict[str, Any]) -> List[Variant]:
        logger.info(f"Generating variants for {config.experiment_type} experiment")
        
        variants = []
        
        # In a real app, this calls an LLM or reads from the existing job_data variants.
        if config.experiment_type == "Title":
            base_title = "What is DHCP?" # Mock base title
            if "script" in job_data and "title" in job_data["script"]:
                base_title = job_data["script"]["title"]
                
            variants = [
                Variant(variant_id=str(uuid.uuid4()), content=f"{base_title}"), # Control
                Variant(variant_id=str(uuid.uuid4()), content=f"{base_title} Explained in 5 Minutes"),
                Variant(variant_id=str(uuid.uuid4()), content=f"How {base_title} Gives You an IP Address")
            ]
        elif config.experiment_type == "Thumbnail":
            variants = [
                Variant(variant_id=str(uuid.uuid4()), content="Thumbnail A Path"),
                Variant(variant_id=str(uuid.uuid4()), content="Thumbnail B Path")
            ]
        else:
            raise ValueError(f"Generator does not support {config.experiment_type}")
            
        logger.info(f"Generated {len(variants)} variants")
        return variants
