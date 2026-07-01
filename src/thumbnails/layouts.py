from typing import List
from .models import ThumbnailLayout

def get_default_layouts() -> List[ThumbnailLayout]:
    return [
        ThumbnailLayout(
            name="Layout A",
            background_type="gradient",
            elements=["Large Title", "Primary Object", "Logo"]
        ),
        ThumbnailLayout(
            name="Layout B",
            background_type="solid",
            elements=["Diagram", "Question Text", "Arrow", "Logo"]
        )
    ]
