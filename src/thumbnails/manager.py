import logging
import os
import time
import json
from typing import Dict, Any, List

from .models import ThumbnailVariant, ThumbnailResult
from .planner import ThumbnailPlanner
from .layouts import get_default_layouts
from .ai_generator import AIGenerator
from .composer import ThumbnailComposer
from .scorer import ThumbnailScorer
from .validator import ThumbnailValidator
from .optimizer import ThumbnailOptimizer
from .cache import ThumbnailCache

logger = logging.getLogger(__name__)

class ThumbnailManager:
    def __init__(self):
        self.planner = ThumbnailPlanner()
        self.ai_generator = AIGenerator()
        self.composer = ThumbnailComposer()
        self.scorer = ThumbnailScorer()
        self.validator = ThumbnailValidator()
        self.optimizer = ThumbnailOptimizer()
        self.cache = ThumbnailCache()
        
    def generate_thumbnails_for_script(self, script: Dict[str, Any], output_dir: str) -> ThumbnailResult:
        logger.info("Starting thumbnail generation orchestration")
        
        # Check cache
        cached = self.cache.get(script)
        if cached:
            logger.info("Thumbnail cache hit!")
            return ThumbnailResult(**cached)
            
        # 1. Plan concepts
        concepts = self.planner.plan(script)
        
        # 2. Get Layouts
        layouts = get_default_layouts()
        
        variants: List[ThumbnailVariant] = []
        variant_paths = []
        
        # 3. Generate variants
        # MVP: Generate 1 variant per concept using default layout
        for i, concept in enumerate(concepts):
            layout = layouts[i % len(layouts)]
            variant_id = f"variant_{i}_{int(time.time())}"
            raw_path = os.path.join(output_dir, f"{variant_id}_raw.png")
            
            # AI Generation
            base_img = self.ai_generator.generate("template", concept, layout, raw_path)
            
            # Composition
            composed_path = os.path.join(output_dir, f"{variant_id}_composed.png")
            final_img = self.composer.compose(base_img, concept, layout, composed_path)
            
            # Optimization
            opt_img = self.optimizer.optimize(final_img)
            
            # Validation
            if self.validator.validate(opt_img):
                variant = ThumbnailVariant(
                    variant_id=variant_id,
                    concept=concept,
                    layout=layout,
                    image_path=opt_img
                )
                variant.score = self.scorer.score(variant)
                variants.append(variant)
                variant_paths.append(opt_img)
                
        if not variants:
            raise RuntimeError("No valid thumbnails could be generated.")
            
        # 4. Select best variant
        variants.sort(key=lambda v: v.score.overall, reverse=True)
        best_variant = variants[0]
        
        main_path = os.path.join(output_dir, "thumbnail_main.png")
        import shutil
        shutil.copy2(best_variant.image_path, main_path)
        
        # 5. Save Metadata
        meta_path = os.path.join(output_dir, "thumbnail_metadata.json")
        metadata = {
            "selected_path": main_path,
            "variant_paths": variant_paths,
            "scores": {v.variant_id: v.score.model_dump() for v in variants}
        }
        with open(meta_path, 'w') as f:
            json.dump(metadata, f)
            
        result = ThumbnailResult(
            selected_path=main_path,
            variant_paths=variant_paths,
            metadata_path=meta_path
        )
        
        # 6. Cache
        cache_data = result.model_dump()
        self.cache.set(script, cache_data)
        
        return result
