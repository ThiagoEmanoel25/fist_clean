import os
from pathlib import Path
from typing import List

class PermissionChecker:
    def __init__(self, protected_paths: List[str] = None):
        # Default protected paths on Windows
        self.protected_paths = [
            Path(os.environ.get("SystemRoot", "C:\\Windows")),
            Path(os.environ.get("ProgramFiles", "C:\\Program Files")),
            Path(os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)")),
        ]
        if protected_paths:
            self.protected_paths.extend([Path(p) for p in protected_paths])

    def can_delete(self, target_path: Path, user_role: str) -> bool:
        """
        Checks if the file can be deleted based on path restrictions and role.
        Admin role bypasses some checks, but SystemRoot is always protected.
        """
        resolved_path = target_path.resolve()

        # 1. System Protection (Absolute)
        for protected in self.protected_paths:
            if self._is_subpath(resolved_path, protected):
                return False

        # 2. Role-based checks
        if user_role == "admin":
            return True

        # 3. Regular user restrictions (e.g. can't delete outside their home if strict)
        # For now, we allow if not protected
        return True

    def _is_subpath(self, path: Path, parent: Path) -> bool:
        try:
            path.relative_to(parent)
            return True
        except ValueError:
            return False
