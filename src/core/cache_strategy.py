import os
from pathlib import Path
from typing import List
from src.core.rules import CleaningStrategy
from src.data.filesystem import FileSystemService

class CacheStrategy(CleaningStrategy):
    def __init__(self, filesystem_service: FileSystemService):
        self.fs = filesystem_service
        self.cache_paths = self._identify_cache_paths()

    def _identify_cache_paths(self) -> List[Path]:
        paths = []
        # Common Windows Cache locations
        user_profile = os.environ.get("USERPROFILE")
        if user_profile:
            base = Path(user_profile)
            # Temp folders
            paths.append(base / "AppData" / "Local" / "Temp")
            # Example: pip cache
            paths.append(base / "AppData" / "Local" / "pip" / "cache")
            # Example: npm cache
            paths.append(base / "AppData" / "Local" / "npm-cache")

        # System Temp
        system_root = os.environ.get("SystemRoot")
        if system_root:
            paths.append(Path(system_root) / "Temp")

        return [p for p in paths if p.exists()]

    def identify_candidates(self, root_path: Path = None) -> List[Path]:
        """
        For CacheStrategy, root_path argument acts as a hint, but we primarily target known cache paths.
        If root_path is explicitly checking a cache dir, we scan it.
        Otherwise, we scan our predefined cache list.
        """
        candidates = []

        target_paths = self.cache_paths
        if root_path and any(str(root_path).startswith(str(cp)) for cp in self.cache_paths):
            # If the user points specifically to a subfolder of a cache (or a cache itself), just scan that.
            target_paths = [root_path]

        for path in target_paths:
            # We delete everything inside cache folders usually, but let's be safe and scan recursive
            for file_path in self.fs.scan_directory(path):
                candidates.append(file_path)

        return candidates
