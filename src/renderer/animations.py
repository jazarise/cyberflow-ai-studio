from typing import Tuple

class AnimationEngine:
    @staticmethod
    def calculate_state(animation: str, duration: float, elapsed: float) -> Tuple[float, float, int]:
        """
        Returns (x_offset, y_offset, opacity 0-255)
        """
        if duration <= 0:
            return 0.0, 0.0, 255
            
        progress = min(1.0, max(0.0, elapsed / duration))
        
        x_offset = 0.0
        y_offset = 0.0
        opacity = 255
        
        if animation == "fade":
            opacity = int(255 * progress)
        elif animation == "slide_left":
            x_offset = (1.0 - progress) * 500 # slide in from right
        elif animation == "slide_up":
            y_offset = (1.0 - progress) * 500 # slide up from bottom
            opacity = int(255 * progress)
            
        return x_offset, y_offset, opacity
