from __future__ import annotations

from typing import Dict, Any

from radon.complexity import cc_visit


def compute_metrics(src: str) -> Dict[str, Any]:
    blocks = cc_visit(src)
    file_metrics = []
    for b in blocks:
        file_metrics.append({
            "name": b.name,
            "type": b.__class__.__name__,
            "complexity": b.complexity,
            "lineno": b.lineno,
        })
    return {"complexity": file_metrics}
