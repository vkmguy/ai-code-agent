from __future__ import annotations

import ast
from pathlib import Path
from typing import Dict, Any


def parse_file(path: Path) -> Dict[str, Any]:
    src = path.read_text(encoding="utf-8", errors="ignore")
    tree = ast.parse(src, filename=str(path))
    imports, classes, functions = [], [], []
    doc = ast.get_docstring(tree) or ""

    class Visitor(ast.NodeVisitor):
        def visit_Import(self, node):
            for n in node.names: imports.append(n.name)

        def visit_ImportFrom(self, node):
            if node.module: imports.append(node.module)

        def visit_ClassDef(self, node):
            methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
            bases = [getattr(b, "id", getattr(getattr(b, "value", None), "id", None)) for b in node.bases]
            classes.append(
                {"name": node.name, "methods": methods, "bases": [b for b in bases if b], "lineno": node.lineno})

        def visit_FunctionDef(self, node):
            functions.append({"name": node.name, "lineno": node.lineno, "args": len(node.args.args)})

    Visitor().visit(tree)
    loc = len(src.splitlines())
    return {"path": str(path), "doc": doc, "imports": sorted(set(imports)), "classes": classes, "functions": functions,
            "loc": loc, "hash": None, "source": src}
