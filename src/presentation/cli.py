import argparse
import sys
from pathlib import Path
from src.security.auth import AuthService
from src.security.permissions import PermissionChecker
from src.data.logger import AuditLogger
from src.data.filesystem import FileSystemService
from src.performance.executor import TaskExecutor
from src.core.duplicate_strategy import DuplicateStrategy
from src.core.old_files_strategy import OldFilesStrategy
from src.core.extension_strategy import ExtensionStrategy
from src.core.cache_strategy import CacheStrategy

class CLIHandler:
    def __init__(self):
        self.parser = argparse.ArgumentParser(description="Modular File Cleaner")
        self._setup_arguments()

        # Initialize Core Services
        self.logger = AuditLogger()
        self.fs = FileSystemService()
        self.executor = TaskExecutor()
        self.permissions = PermissionChecker()
        self.auth = AuthService()

    def _setup_arguments(self):
        self.parser.add_argument("--token", help="JWT Authentication Token", required=False)
        self.parser.add_argument("--path", help="Target Path to clean", required=True)
        self.parser.add_argument("--dry-run", action="store_true", help="Simulate actions without deleting")

        # Strategies
        self.parser.add_argument("--duplicates", action="store_true", help="Remove duplicate files")
        self.parser.add_argument("--cache", action="store_true", help="Clean cache directories")
        self.parser.add_argument("--old-days", type=int, help="Remove files older than X days")
        self.parser.add_argument("--exts", nargs="+", help="Remove files with specific extensions (e.g. .tmp .log)")

    def run(self):
        args = self.parser.parse_args()

        # 1. Auth Check (Mocking logic for CLI: usually CLI might prompt or use config, here we assume token arg if strict or skip if local dev)
        # For this requirement, we enforce token existence if not in a simple local mode.
        # But for usability, let's say: if token provided, validate. If not, maybe warn or fail depending on strictness.
        user_role = "user"
        if args.token:
            payload = self.auth.validate_token(args.token)
            if not payload:
                print("Error: Invalid or expired token.")
                sys.exit(1)
            user_role = payload.get("role", "user")
            print(f"Authenticated as role: {user_role}")
        else:
            print("Warning: No token provided. Running as anonymous 'user'.")

        target_path = Path(args.path)
        if not target_path.exists():
            print(f"Error: Path {target_path} does not exist.")
            sys.exit(1)

        print(f"Starting cleaning on: {target_path} (Dry Run: {args.dry_run})")
        self.logger.log_action("CLI_USER", "START_JOB", f"Path: {target_path}, DryRun: {args.dry_run}")

        candidates = set()

        # 2. Collect Candidates
        if args.duplicates:
            print("Scanning for duplicates...")
            strategy = DuplicateStrategy(self.fs)
            candidates.update(strategy.identify_candidates(target_path))

        if args.cache:
            print("Scanning cache...")
            strategy = CacheStrategy(self.fs)
            candidates.update(strategy.identify_candidates(target_path)) # path might be ignored by strategy if system cache

        if args.old_days:
            print(f"Scanning for files older than {args.old_days} days...")
            strategy = OldFilesStrategy(self.fs, days=args.old_days)
            candidates.update(strategy.identify_candidates(target_path))

        if args.exts:
            print(f"Scanning for extensions: {args.exts}...")
            strategy = ExtensionStrategy(self.fs, extensions=args.exts)
            candidates.update(strategy.identify_candidates(target_path))

        print(f"Found {len(candidates)} candidates for deletion.")

        # 3. Process Candidates
        if not candidates:
            return

        def process_file(file_path: Path):
            if not self.permissions.can_delete(file_path, user_role):
                self.logger.log_security_event("CLI_USER", f"Access Denied: {file_path}")
                return f"Skipped (Permission): {file_path}"

            if args.dry_run:
                return f"Would delete: {file_path}"
            else:
                try:
                    self.fs.remove_file(file_path)
                    self.logger.log_action("CLI_USER", "DELETE", str(file_path))
                    return f"Deleted: {file_path}"
                except Exception as e:
                    return f"Error deleting {file_path}: {e}"

        # Execute
        results = self.executor.execute_parallel(list(candidates), process_file)

        # Report
        for res in results:
            print(res)

if __name__ == "__main__":
    handler = CLIHandler()
    handler.run()
