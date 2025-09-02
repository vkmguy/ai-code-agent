from __future__ import annotations

from pathlib import Path
from typing import Dict, Any, List

from jinja2 import Template

INDEX_TMPL = Template("""# Codebase Documentation

Modules analyzed: {{ module_count }}
Total LOC: {{ total_loc }}

## Pages
{% for m in modules -%}
- [{{ m.name }}](./{{ m.file_slug }}.md)
{% endfor %}

## Summary of Suggestions
{% for s in suggestions -%}
- {{ s.path }} :: {{ s.entity or "module" }} — {{ s.issue }} — {{ s.hint }}
{% endfor %}
""")

MODULE_TMPL = Template("""# {{ name }}
Path: `{{ path }}`
LOC: {{ loc }}

## Imports
{% for i in imports -%}
- {{ i }}
{% endfor %}

## Classes
{% for c in classes -%}
- {{ c.name }} (methods: {{ c.methods|length }}) bases: {{ c.bases }}
{% endfor %}

## Functions
{% for f in functions -%}
- {{ f.name }} (args: {{ f.args }})
{% endfor %}

## Complexity Blocks
{% for cb in complexity -%}
- {{ cb.name }} ({{ cb.type }}): complexity={{ cb.complexity }} at line {{ cb.lineno }}
{% endfor %}

## Suggestions
{% for s in suggestions -%}
- {{ s.issue }}: {{ s.hint }}{% if s.get('llm_detail') %} — {{ s.llm_detail }}{% endif %}
{% endfor %}
""")


def generate_docs(ast_info: Dict[str, Any], metrics: Dict[str, Any], suggestions: List[Dict[str, Any]], out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)

    by_path_suggestions: Dict[str, List[Dict[str, Any]]] = {}
    for s in suggestions:
        by_path_suggestions.setdefault(s["path"], []).append(s)

    modules_meta, total_loc = [], 0
    for mod in ast_info["modules"]:
        name = Path(mod["path"]).name
        slug = name.replace(".py", "")
        total_loc += mod.get("loc", 0)
        m_metrics = metrics.get(mod["path"], {})
        complexity = m_metrics.get("complexity", [])
        md = MODULE_TMPL.render(
            name=name, path=mod["path"], loc=mod.get("loc", 0),
            imports=mod.get("imports", []), classes=mod.get("classes", []),
            functions=mod.get("functions", []), complexity=complexity,
            suggestions=by_path_suggestions.get(mod["path"], []),
        )
        (out_dir / f"{slug}.md").write_text(md, encoding="utf-8")
        modules_meta.append({"name": name, "file_slug": slug})

    idx = INDEX_TMPL.render(
        module_count=len(ast_info["modules"]),
        total_loc=total_loc,
        modules=modules_meta,
        suggestions=suggestions[:200]
    )
    (out_dir / "index.md").write_text(idx, encoding="utf-8")
