from pathlib import Path
from typing import List, Set
from src.core.rules import CleaningStrategy
from src.data.filesystem import FileSystemService

class ExtensionStrategy(CleaningStrategy):
    def __init__(self, filesystem_service: FileSystemService, extensions: List[str]):
        self.fs = filesystem_service
        # Ensure extensions start with dot and are lowercase
        self.extensions: Set[str] = {ext.lower() if ext.startswith('.') else f'.{ext.lower()}' for ext in extensions}

    def identify_candidates(self, root_path: Path) -> List[Path]:
        candidates = []
        for file_path in self.fs.scan_directory(root_path):
            if file_path.suffix.lower() in self.extensions:
                candidates.append(file_path)
        return candidates
