from typing import List, Dict
from .models import Keyframe, AnimationDef
from .easing import Easing

class KeyframeGenerator:
    @staticmethod
    def generate(
        start_time_ms: int,
        anim_def: AnimationDef,
        fps: int = 30
    ) -> List[Keyframe]:
        """
        Generates a discrete sequence of keyframes based on the animation definition.
        """
        keyframes = []
        duration = anim_def.duration_ms
        if duration <= 0:
            return keyframes
            
        easing_func = Easing.get_easing_func(anim_def.easing_type)
        
        # Calculate how many frames
        frame_duration_ms = 1000 // fps
        num_frames = max(1, duration // frame_duration_ms)
        
        for i in range(num_frames + 1):
            t = i / num_frames # Normalized time 0.0 to 1.0
            eased_t = easing_func(t)
            
            timestamp = start_time_ms + int(duration * t)
            
            props = {}
            for prop in anim_def.target_properties:
                start_val = anim_def.start_values.get(prop, 0.0)
                end_val = anim_def.end_values.get(prop, 1.0)
                # Linear interpolate using eased_t
                current_val = start_val + (end_val - start_val) * eased_t
                props[prop] = current_val
                
            keyframes.append(Keyframe(timestamp_ms=timestamp, properties=props))
            
        return keyframes
