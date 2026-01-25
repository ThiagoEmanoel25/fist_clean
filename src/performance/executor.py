from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from typing import List, Callable, Any
from pathlib import Path
import os

class TaskExecutor:
    def __init__(self, max_workers: int = None):
        # Default to number of CPUs
        self.max_workers = max_workers if max_workers else (os.cpu_count() or 4)

    def execute_parallel(self, items: List[Any], func: Callable[[Any], Any]) -> List[Any]:
        """
        Executes a function on a list of items in parallel using threads.
        Best for I/O bound tasks like file deletion or stats.
        """
        results = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Map returns an iterator of results in the matching order
            for result in executor.map(func, items):
                results.append(result)
        return results

    def execute_cpu_bound(self, items: List[Any], func: Callable[[Any], Any]) -> List[Any]:
        """
        Executes a function using processes. Best for hashing large files.
        """
        results = []
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            for result in executor.map(func, items):
                results.append(result)
        return results
