from __future__ import annotations

from pathlib import Path

import yaml

DEFAULT_CONFIG = {
    "paths": {"include": ["."],
              "exclude_dirs": [".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__"]},
    "analysis": {"max_file_loc": 500, "god_class_methods": 15, "if_elif_threshold": 5, "high_complexity": 10,
                 "long_param_threshold": 8},
    "checks": {"srp": True, "ocp": True, "isp": True, "dip": True, "perf": True, "style": True},
    "output": {"docs_dir": "docs", "diagrams_dir": "docs/diagrams"},
    "llm": {"enabled": False, "provider": "openai", "model": "gpt-4o-mini", "max_issues": 30}
}

CONFIG_FILE = ".codeagent.yml"


def load_config(root: Path) -> dict:
    cfg_path = root / CONFIG_FILE
    if cfg_path.exists():
        return _merge(DEFAULT_CONFIG, yaml.safe_load(cfg_path.read_text()) or {})
    return DEFAULT_CONFIG


def init_config(root: Path) -> Path:
    cfg_path = root / CONFIG_FILE
    if not cfg_path.exists():
        cfg_path.write_text(yaml.safe_dump(DEFAULT_CONFIG, sort_keys=False))
    return cfg_path


def _merge(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in b.items():
        if isinstance(v, dict) and k in out and isinstance(out[k], dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out
