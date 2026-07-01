from abc import ABC, abstractmethod
from .models import ThumbnailConcept, ThumbnailLayout

class BaseThumbnailProvider(ABC):
    def __init__(self, config: dict = None):
        self.config = config or {}

    @abstractmethod
    def generate_image(self, concept: ThumbnailConcept, layout: ThumbnailLayout, output_path: str) -> str:
        """
        Generates a thumbnail image and saves it to output_path.
        Returns the path to the generated image.
        """
        pass
