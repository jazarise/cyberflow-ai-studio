from abc import ABC, abstractmethod
from typing import List
from src.research.models import RawSourceData

class BaseProvider(ABC):
    @abstractmethod
    def collect(self) -> List[RawSourceData]:
        pass
