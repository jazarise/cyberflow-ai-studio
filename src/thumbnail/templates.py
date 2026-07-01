from .models import ThumbnailTemplate, ThumbnailLayout

class TemplateRegistry:
    TEMPLATES = {
        "Beginner": ThumbnailTemplate(
            name="Beginner",
            bg_color=(230, 240, 255), # Light Blue
            layout=ThumbnailLayout()
        ),
        "Networking": ThumbnailTemplate(
            name="Networking",
            bg_color=(220, 255, 230), # Light Green
            layout=ThumbnailLayout()
        ),
        "Default": ThumbnailTemplate(
            name="Default",
            bg_color=(240, 240, 240), # Light Gray
            layout=ThumbnailLayout()
        )
    }

    @classmethod
    def get_template(cls, category: str, difficulty: str) -> ThumbnailTemplate:
        if difficulty.lower() == "beginner":
            return cls.TEMPLATES["Beginner"]
        if category in cls.TEMPLATES:
            return cls.TEMPLATES[category]
        return cls.TEMPLATES["Default"]
