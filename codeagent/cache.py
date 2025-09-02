from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, Any

CACHE_FILE = ".codeagent_cache.json"
VERSION = 1


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_cache(root: Path) -> Dict[str, Any]:
    p = root / CACHE_FILE
    if p.exists():
        try:
            data = json.loads(p.read_text())
            if data.get("version") == VERSION:
                return data
        except Exception:
            pass
    return {"version": VERSION, "files": {}}


def save_cache(root: Path, cache: Dict[str, Any]):
    (root / CACHE_FILE).write_text(json.dumps(cache, indent=2))


def get_file_entry(cache: Dict[str, Any], path: str) -> Dict[str, Any] | None:
    return cache["files"].get(path)


def set_file_entry(cache: Dict[str, Any], path: str, entry: Dict[str, Any]):
    cache["files"][path] = entry
