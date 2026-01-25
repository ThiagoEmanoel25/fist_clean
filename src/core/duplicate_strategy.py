import hashlib
from typing import List, Dict
from pathlib import Path
from collections import defaultdict
from src.core.rules import CleaningStrategy
from src.data.filesystem import FileSystemService

class DuplicateStrategy(CleaningStrategy):
    def __init__(self, filesystem_service: FileSystemService):
        self.fs = filesystem_service

    def identify_candidates(self, root_path: Path) -> List[Path]:
        files_by_size: Dict[int, List[Path]] = defaultdict(list)

        # 1. Group by size (fastest filter)
        for file_path in self.fs.scan_directory(root_path):
            try:
                size = file_path.stat().st_size
                if size > 0: # Ignore empty files for duplicates? Or include?
                    files_by_size[size].append(file_path)
            except OSError:
                continue

        # 2. Hash files with same size
        duplicates: List[Path] = []
        for size, files in files_by_size.items():
            if len(files) < 2:
                continue

            hashes: Dict[str, Path] = {}
            for file in files:
                try:
                    file_hash = self._calculate_hash(file)
                    if file_hash in hashes:
                        # Found a duplicate! Keep the first one, mark this one for deletion
                        duplicates.append(file)
                    else:
                        hashes[file_hash] = file
                except OSError:
                    continue

        return duplicates

    def _calculate_hash(self, path: Path, chunk_size: int = 4096) -> str:
        hasher = hashlib.md5()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
