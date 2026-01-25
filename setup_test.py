import os
import time
from pathlib import Path

def setup_test_env():
    root = Path("test_env")
    root.mkdir(exist_ok=True)

    # 1. Duplicates
    (root / "dupe1.txt").write_text("CONTENT_A")
    (root / "dupe2.txt").write_text("CONTENT_A")
    (root / "unique.txt").write_text("CONTENT_B")

    # 2. Temp extensions
    (root / "temp.log").write_text("LOG_DATA")
    (root / "temp.tmp").write_text("TEMP_DATA")

    # 3. Old files
    old_file = root / "old.txt"
    old_file.write_text("OLD_DATA")
    # Set modify time to 40 days ago
    old_time = time.time() - (40 * 86400)
    os.utime(old_file, (old_time, old_time))

    print(f"Test environment created at {root.absolute()}")

if __name__ == "__main__":
    setup_test_env()
