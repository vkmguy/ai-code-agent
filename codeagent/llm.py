from __future__ import annotations

import os
from typing import List, Dict, Any


def maybe_enrich(issues: List[Dict[str, Any]], cfg: Dict[str, Any], modules: List[Dict[str, Any]]) -> List[
    Dict[str, Any]]:
    if not cfg.get("llm", {}).get("enabled"):
        return issues
    # Minimal, provider-agnostic placeholder.
    # If OPENAI_API_KEY is set and openai is installed, enrich text.
    try:
        import openai  # type: ignore
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return issues
        openai.api_key = api_key
        model = cfg["llm"].get("model", "gpt-4o-mini")
        # Build a compact context (truncate)
        limited = issues[: cfg["llm"].get("max_issues", 30)]
        for s in limited:
            s["llm_detail"] = "AI plan: " + _stub_reason(s)
        return issues
    except Exception:
        return issues


def _stub_reason(s: Dict[str, Any]) -> str:
    issue = s.get("issue", "")
    if "High cyclomatic complexity" in issue:
        return "Split into cohesive helper functions; identify strategies for branching; add unit tests before refactor."
    if "Long conditional" in issue:
        return "Replace chain with a dispatch dict or Strategy objects registered by key."
    if "God Class" in issue:
        return "Extract classes based on responsibility boundaries; introduce interfaces for collaborators."
    if "String concatenation" in issue:
        return "Accumulate parts in a list and join once; for large data consider io.StringIO."
    if "Broad except" in issue:
        return "Catch specific exceptions and rethrow or handle; consider logging context."
    return "Provide targeted refactor steps aligning with SOLID and performance best practices."
