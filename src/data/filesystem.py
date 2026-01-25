import os
from pathlib import Path
import shutil
from typing import Generator

class FileSystemService:
    def scan_directory(self, root_path: str) -> Generator[Path, None, None]:
        """Recursively yields file paths from the root path."""
        root = Path(root_path)
        if not root.exists():
            return

        for path in root.rglob("*"):
            if path.is_file():
                yield path

    def get_file_stats(self, path: Path) -> os.stat_result:
        return path.stat()

    def remove_file(self, path: Path):
        """Permanently removes a file."""
        os.remove(path)

    def remove_directory(self, path: Path):
        """Recursively removes a directory."""
        shutil.rmtree(path)
