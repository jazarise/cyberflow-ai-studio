from PIL import Image, ImageDraw, ImageFont
from src.visuals.models import ScenePlan
from .config import default_config
from .assets import AssetLoader
from .animations import AnimationEngine
import logging

logger = logging.getLogger(__name__)

class FrameComposer:
    def __init__(self, config=default_config):
        self.config = config
        self.asset_loader = AssetLoader()

    def compose_frame(self, scene: ScenePlan, time_sec: float) -> bytes:
        """
        Creates a single video frame for the given timestamp and returns raw RGB bytes.
        """
        frame = Image.new("RGB", (self.config.width, self.config.height), color=(30, 30, 30))
        
        if not scene:
            return frame.tobytes()
            
        scene_elapsed = time_sec - scene.start
        
        # 1. Background
        # In MVP, just a solid color or generic background based on scene.background
        # (Assuming scene.background might be an asset ID if it doesn't match default colors)
        
        # 2. Objects
        for obj in scene.objects:
            img = self.asset_loader.get_asset(obj.asset_ref)
            
            # Default positions (centered)
            # In a real app, x_percent/y_percent would map to actual pixels
            # We assume objects are centered around their x_percent, y_percent
            w, h = img.size
            base_x = int((self.config.width * (obj.x_percent / 100)) - (w / 2))
            base_y = int((self.config.height * (obj.y_percent / 100)) - (h / 2))
            
            # Apply Animations
            x_offset, y_offset, opacity = 0.0, 0.0, 255
            for anim in scene.animations:
                if anim.object_id == obj.id:
                    x_off, y_off, op = AnimationEngine.calculate_state(anim.animation, anim.duration, scene_elapsed)
                    x_offset += x_off
                    y_offset += y_off
                    opacity = min(opacity, op)
            
            final_x = int(base_x + x_offset)
            final_y = int(base_y + y_offset)
            
            # Apply opacity (alpha blending)
            if opacity < 255:
                # Create a layer to adjust opacity of this specific object
                mask = img.split()[3] if img.mode == 'RGBA' else None
                if mask:
                    mask = mask.point(lambda p: p * (opacity / 255))
                    img.putalpha(mask)
                else:
                    img.putalpha(opacity)
            
            # Paste onto frame
            frame.paste(img, (final_x, final_y), mask=img if img.mode == 'RGBA' else None)
            
        return frame.tobytes()
