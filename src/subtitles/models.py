from pydantic import BaseModel, Field

class SubtitleStyle(BaseModel):
    font_family: str = "Arial"
    font_size: int = 14
    position: str = "Bottom-Center"
    outline: bool = True
    max_lines: int = 2
    max_chars_per_line: int = 25

class SubtitleSegment(BaseModel):
    text: str
    start_time_ms: int
    end_time_ms: int

    @property
    def duration_ms(self) -> int:
        return self.end_time_ms - self.start_time_ms
