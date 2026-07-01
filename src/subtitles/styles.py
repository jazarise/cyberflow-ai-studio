from .models import SubtitleStyle

class StyleEngine:
    def __init__(self, style: SubtitleStyle = None):
        self.style = style or SubtitleStyle()

    def get_ass_header(self) -> str:
        """
        For future compatibility (e.g. ASS rendering), centralizes style.
        """
        # We export to SRT primarily, but centralizing style here.
        return f"[V4+ Styles]\nStyle: Default,{self.style.font_family},{self.style.font_size},&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,2,10,10,10,1\n"
