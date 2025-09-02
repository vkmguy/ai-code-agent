from __future__ import annotations

import re
from typing import Dict, Any, List

from codeagent.llm import maybe_enrich

InfraLibs = {"psycopg2", "pymysql", "sqlite3", "boto3", "requests"}
BadExcepts = re.compile(r"except\s*:\s*|except\s+Exception\s*:")


def detect_issues(ast_modules: List[Dict[str, Any]], metrics_by_path: Dict[str, Any], cfg: Dict[str, Any]) -> List[
    Dict[str, Any]]:
    A = cfg["analysis"]
    C = cfg["checks"]
    issues: List[Dict[str, Any]] = []

    for mod in ast_modules:
        path, loc, imports = mod["path"], mod["loc"], mod.get("imports", [])
        m = metrics_by_path.get(path, {})
        complexity = m.get("complexity", [])

        # SRP / size
        if C["srp"] and loc > A["max_file_loc"]:
            issues.append(
                {"path": path, "entity": None, "issue": "Large module", "hint": "Split into cohesive modules (SRP)."})
        for cls in mod.get("classes", []):
            if C["srp"] and len(cls["methods"]) >= A["god_class_methods"]:
                issues.append({"path": path, "entity": cls["name"], "issue": "God Class candidate",
                               "hint": "Decompose class; introduce Facade/Services (SRP)."})

        # Complexity
        for cb in complexity:
            if cb["complexity"] >= A["high_complexity"]:
                issues.append({"path": path, "entity": cb["name"], "issue": "High cyclomatic complexity",
                               "hint": "Extract methods; apply Strategy/Template Method."})

        # OCP: long if/elif chains
        if C["ocp"]:
            try:
                txt = mod["source"]
                if txt.count("elif ") >= A["if_elif_threshold"]:
                    issues.append({"path": path, "entity": None, "issue": "Long conditional",
                                   "hint": "Replace with polymorphism (Strategy/State) or dispatch map (OCP)."})
            except Exception:
                pass

        # ISP: many params
        if C["isp"]:
            for f in mod.get("functions", []):
                if f.get("args", 0) >= cfg["analysis"]["long_param_threshold"]:
                    issues.append({"path": path, "entity": f["name"], "issue": "Many parameters",
                                   "hint": "Group parameters into Value Object; split responsibility (ISP/SRP)."})

        # DIP: concrete infra imports
        if C["dip"] and any(imp.split(".")[0] in InfraLibs for imp in imports):
            issues.append({"path": path, "entity": None, "issue": "Direct dependency on infrastructure",
                           "hint": "Depend on abstractions; introduce repository/port interface (DIP)."})

        # Performance
        if C["perf"]:
            txt = mod.get("source", "")
            if re.search(r"for\s+\w+\s+in\s+range\(.+\):\s*\n\s*\w+\s*\+=\s*", txt):
                issues.append({"path": path, "entity": None, "issue": "String concatenation in loop",
                               "hint": "Use list accumulator + ''.join()."})
            if "time.sleep(" in txt and "retry" not in txt.lower():
                issues.append({"path": path, "entity": None, "issue": "Potential blocking sleep",
                               "hint": "Use retry/backoff or async."})
            if re.search(r"requests\.(get|post|put|delete)\(", txt) and "Session(" not in txt:
                issues.append({"path": path, "entity": None, "issue": "HTTP call without session reuse",
                               "hint": "Use requests.Session() for connection pooling."})

        # Style / safety
        if C["style"]:
            txt = mod.get("source", "")
            if BadExcepts.search(txt):
                issues.append({"path": path, "entity": None, "issue": "Broad except",
                               "hint": "Catch specific exceptions or re-raise."})

    return issues


def generate_suggestions(ast_info: Dict[str, Any], metrics: Dict[str, Any], cfg: Dict[str, Any]) -> List[
    Dict[str, Any]]:
    ast_modules = ast_info["modules"]
    # map path -> metrics
    m_by_path = {p: v for p, v in metrics.items()}
    issues = detect_issues(ast_modules, m_by_path, cfg)
    # Optional LLM enrichment
    return maybe_enrich(issues, cfg, ast_modules)
