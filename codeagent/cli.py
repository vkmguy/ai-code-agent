from __future__ import annotations

import json
from pathlib import Path

import typer
from rich import print

from codeagent.ast_parser import parse_file
from codeagent.cache import load_cache, save_cache, sha256_text, get_file_entry, set_file_entry
from codeagent.config import load_config, init_config
from codeagent.diagrams import write_plantuml
from codeagent.heuristics import generate_suggestions
from codeagent.metrics import compute_metrics
from codeagent.scanner import discover_python_files
from codeagent.wiki import generate_docs

app = typer.Typer(add_completion=False, help="CodeAgent - Code analysis & docs generator (MVP)")


@app.command()
def init():
    """Create a default .codeagent.yml config file."""
    root = Path(".").resolve()
    path = init_config(root)
    print(f"[green]Created/updated config at {path}[/green]")


@app.command()
def analyze(path: str = ".", out: str = None, no_cache: bool = False):
    """
    Analyze codebase at 'path' and generate suggestions + docs into 'out' (default from config).
    """
    root = Path(path).resolve()
    cfg = load_config(root)
    out_dir = Path(out or cfg["output"]["docs_dir"]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    exclude = set(cfg["paths"]["exclude_dirs"])
    files = discover_python_files(root, exclude)
    if not files:
        print(f"[yellow]No Python files found under {root}[/yellow]")
        raise typer.Exit(1)

    cache = {} if no_cache else load_cache(root)
    ast_modules = []
    metrics = {}

    print(f"[green]Scanning {len(files)} files...[/green]")
    for f in files:
        src = f.read_text(encoding="utf-8", errors="ignore")
        h = sha256_text(src)
        entry = None if no_cache else get_file_entry(cache, str(f))
        if entry and entry.get("hash") == h:
            # reuse cached summaries
            ast_summary = entry.get("ast")
            met = entry.get("metrics")
        else:
            ast_summary = parse_file(f)
            ast_summary["hash"] = h
            ast_summary["source"] = src  # retained for heuristics (can strip later)
            met = compute_metrics(src)
            if not no_cache:
                set_file_entry(cache, str(f),
                               {"hash": h, "ast": {k: v for k, v in ast_summary.items()}, "metrics": met})
        ast_modules.append({k: v for k, v in ast_summary.items() if k != "source"})
        metrics[str(f)] = met

    ast_info = {"modules": ast_modules}
    suggestions = generate_suggestions(ast_info, metrics, cfg)

    # Persist artifacts
    report = {"config": cfg, "ast": ast_info, "metrics": metrics, "suggestions": suggestions}
    (out_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    generate_docs(ast_info, metrics, suggestions, out_dir)
    write_plantuml(ast_info, Path(cfg["output"]["diagrams_dir"]).resolve() / "class_diagram.puml")

    if cache:
        save_cache(root, cache)

    print(f"[green]Analysis complete. See {out_dir}[/green]")


def main():
    app()
