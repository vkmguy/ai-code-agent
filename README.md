CodeAgent MVP

Install (local dev):
- python -m venv .venv && source .venv/bin/activate
- pip install -e .

Usage:
- codeagent init
- codeagent analyze . --out docs
- Open docs/index.md and docs/diagrams/class_diagram.puml

Optional AI enrichment:
- pip install ".[llm]"
- export OPENAI_API_KEY=sk-...
- Enable in .codeagent.yml: llm.enabled: true

Tips:
- Adjust thresholds in .codeagent.yml
- Cache file .codeagent_cache.json speeds up incremental runs
