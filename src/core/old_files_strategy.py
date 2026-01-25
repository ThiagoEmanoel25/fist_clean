import time
import os
from pathlib import Path
from typing import List
from src.core.rules import CleaningStrategy
from src.data.filesystem import FileSystemService

class OldFilesStrategy(CleaningStrategy):
    def __init__(self, filesystem_service: FileSystemService, days: int = 30):
        self.fs = filesystem_service
        self.days = days
        self.cutoff_time = time.time() - (days * 86400)

    def identify_candidates(self, root_path: Path) -> List[Path]:
        candidates = []
        for file_path in self.fs.scan_directory(root_path):
            try:
                # modify time
                mtime = file_path.stat().st_mtime
                if mtime < self.cutoff_time:
                    candidates.append(file_path)
            except OSError:
                continue
        return candidates
