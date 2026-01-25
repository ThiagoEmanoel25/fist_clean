from abc import ABC, abstractmethod
from typing import List
from pathlib import Path

class CleaningStrategy(ABC):
    @abstractmethod
    def identify_candidates(self, root_path: Path) -> List[Path]:
        """Returns a list of files identified for cleaning."""
        pass
