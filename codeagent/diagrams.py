from __future__ import annotations

from pathlib import Path
from typing import Dict, Any


def write_plantuml(ast_info: Dict[str, Any], out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["@startuml", "skinparam classAttributeIconSize 0"]
    for mod in ast_info["modules"]:
        for cls in mod.get("classes", []):
            lines.append(f'class {cls["name"]} {{')
            for m in cls.get("methods", []):
                lines.append(f'  + {m}()')
            lines.append("}")
    # add simple module-dependency notes
    for mod in ast_info["modules"]:
        module_name = Path(mod["path"]).stem
        for imp in mod.get("imports", []):
            imp_name = imp.split(".")[0]
            lines.append(f'[{module_name}] ..> [{imp_name}] : imports')
    lines.append("@enduml")
    out_path.write_text("\n".join(lines), encoding="utf-8")
