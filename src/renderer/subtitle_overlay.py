import os

class SubtitleOverlay:
    @staticmethod
    def get_ffmpeg_filter(srt_path: str) -> str:
        """
        Returns the FFmpeg filter string to burn subtitles into the video.
        """
        if not os.path.exists(srt_path):
            return ""
            
        # Escape path for FFmpeg filter
        safe_path = srt_path.replace("\\", "/").replace(":", "\\:")
        
        # Hard-burn using the 'subtitles' filter
        # Allows for custom styles: bottom center, outline, specific font
        style = "Alignment=2,Outline=1,Shadow=1,MarginV=20,FontSize=24"
        return f"subtitles='{safe_path}':force_style='{style}'"
