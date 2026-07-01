from typing import Dict, Any, List
from .models import VisualPlan, ScenePlan, VisualObject, AnimationPlan, SubtitlePlan

class TimelinePlanner:
    def create_plan(self, lesson_id: str, storyboard_json: Dict[str, Any]) -> VisualPlan:
        """
        Converts the AI JSON Storyboard output into a deterministic VisualPlan with exact timing.
        """
        scenes_data = storyboard_json.get("scenes", [])
        
        scene_plans = []
        current_time = 0.0
        
        for i, scene_data in enumerate(scenes_data):
            duration = float(scene_data.get("duration_seconds", 5))
            start_time = current_time
            end_time = current_time + duration
            
            # Map Objects
            objects = []
            for asset_ref in scene_data.get("required_assets", []):
                objects.append(VisualObject(
                    id=f"obj_{asset_ref}_{i}",
                    asset_ref=asset_ref,
                    x_percent=50.0,
                    y_percent=50.0,
                    scale=1.0
                ))
                
            # Map Animations
            animations = []
            for anim in scene_data.get("suggested_animations", []):
                if objects:
                    # Assign animation to first object for simplicity in MVP
                    animations.append(AnimationPlan(
                        object_id=objects[0].id,
                        animation=anim,
                        duration=0.5
                    ))
                    
            # Map Subtitles
            # A simple heuristic: split the narration into roughly 5-word chunks and distribute evenly
            subtitles = []
            narration = scene_data.get("narration_snippet", "")
            if narration:
                words = narration.split()
                chunk_size = 6
                chunks = [" ".join(words[j:j+chunk_size]) for j in range(0, len(words), chunk_size)]
                
                chunk_duration = duration / len(chunks) if chunks else duration
                chunk_start = start_time
                for chunk in chunks:
                    subtitles.append(SubtitlePlan(
                        text=chunk,
                        start=round(chunk_start, 2),
                        end=round(chunk_start + chunk_duration, 2),
                        highlight_keywords=[]
                    ))
                    chunk_start += chunk_duration
            
            scene_plans.append(ScenePlan(
                id=i + 1,
                start=round(start_time, 2),
                end=round(end_time, 2),
                duration=round(duration, 2),
                transition=scene_data.get("transition_out", "cut"),
                objects=objects,
                animations=animations,
                subtitles=subtitles
            ))
            
            current_time = end_time
            
        return VisualPlan(
            lesson_id=lesson_id,
            video_duration=round(current_time, 2),
            scenes=scene_plans
        )
