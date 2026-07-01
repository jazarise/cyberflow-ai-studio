import textwrap
from PIL import ImageDraw, ImageFont
from .models import ThumbnailLayout

class TextLayout:
    @staticmethod
    def draw_wrapped_text(draw: ImageDraw.ImageDraw, text: str, layout: ThumbnailLayout, font_name: str):
        """
        Wraps text and scales it down to fit within the designated text box.
        """
        box_x, box_y = layout.text_box_xy
        box_w, box_h = layout.text_box_size
        
        # Try finding a font size that fits. 
        # Start large and scale down.
        max_font_size = 120
        min_font_size = 30
        
        current_size = max_font_size
        font = None
        wrapped_lines = []
        
        while current_size >= min_font_size:
            try:
                font = ImageFont.truetype(font_name, current_size)
            except IOError:
                font = ImageFont.load_default()
                
            # Estimate character width roughly
            # (Pillow requires actual drawing to get perfect bounds, but we approximate wrap width)
            avg_char_width = current_size * 0.6
            chars_per_line = max(1, int(box_w / avg_char_width))
            
            wrapped_lines = textwrap.wrap(text, width=chars_per_line)
            
            total_height = len(wrapped_lines) * current_size * 1.2 # 1.2 line height
            
            if total_height <= box_h:
                break
                
            current_size -= 10
            
        # Draw the lines
        y = box_y
        for line in wrapped_lines:
            # We use textbbox or simple text drawing
            draw.text((box_x, y), line, font=font, fill=(0,0,0))
            y += int(current_size * 1.2)
