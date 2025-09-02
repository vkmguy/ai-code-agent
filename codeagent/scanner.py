from pathlib import Path
from typing import List, Set


def discover_python_files(root: Path, exclude_dirs: Set[str]) -> List[Path]:
    files = []
    for p in root.rglob("*.py"):
        if any(part in exclude_dirs for part in p.parts):
            continue
        files.append(p)
    return files
