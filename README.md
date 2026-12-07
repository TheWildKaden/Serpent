# Serpent

A laptop-oriented Ollama configuration based on **Gemma 4 E2B**, with native tool calling and a Python MCP server for internet access and local datasets. This customizes Gemma weights; it is not a newly trained model or a fork of Google's inference source.

## Web chat on Vercel

The [`web/`](web/README.md) app adds a responsive streaming chat interface using hosted Gemma 4 through Vercel AI Gateway. Vercel hosts the application and routes inference to model providers; it does not run the local Ollama process. The app is deployed at [serpent-beta-inky.vercel.app](https://serpent-beta-inky.vercel.app). Live inference is currently blocked by Vercel’s payment-method verification for AI Gateway credits.

## Install

Install current [Ollama](https://ollama.com/download) and start the app or `ollama serve`. On Linux/macOS or WSL:

```sh
./install.sh
```

The script uses uv when available (downloading Python 3.12 if needed), otherwise Python 3.10+ with venv. Install Python or uv first if neither exists. Dependencies live in `.venv`; Rust is not needed. `./install.sh --deps-only` installs dependencies without downloading model weights. Normal installation creates `serpent` and `serpent-laptop`; reruns update those names.

Gemma E2B still needs several GB for weights plus runtime/context memory. Prefer 16 GB+ RAM and sufficient disk; 8 GB machines may struggle. CPU inference is slower. Laptop speed and Celeris comparisons have not been benchmarked.

## Coding clients

Install your chosen client separately, then run from your project:

```sh
ollama launch codex --model serpent
ollama launch opencode --model serpent
ollama launch claude --model serpent
```

Current Ollama supplies the integrations and compatible APIs. These commands may configure the client; its tool approval settings still apply. Serpent uses 64K context for coding agents. For short standalone sessions with less memory:

```sh
ollama run serpent-laptop --think=false
```

The 8K laptop profile is not recommended for clients with large system prompts. Keep thinking off where supported, keep prompts short and reuse loaded models for lower latency. Sampling values follow Gemma recommendations.

## Internet and datasets

`ollama run` alone does not execute tools. Register this MCP server in your coding client for `web_search`, `web_fetch` and `dataset_search`. Replace paths with absolute paths.

Codex:

```sh
codex mcp add serpent-tools -- /absolute/path/Serpent/.venv/bin/python /absolute/path/Serpent/serpent.py mcp
```

Claude Code:

```sh
claude mcp add --transport stdio serpent-tools -- /absolute/path/Serpent/.venv/bin/python /absolute/path/Serpent/serpent.py mcp
```

OpenCode: merge into `opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "serpent-tools": {
      "type": "local",
      "command": ["/absolute/path/Serpent/.venv/bin/python", "/absolute/path/Serpent/serpent.py", "mcp"],
      "enabled": true
    }
  }
}
```

DDGS internet search needs network access and may be rate-limited by upstream services. Fetch returns public text/HTML, not rendered browser pages, caps output at 64 KB and rejects redirects. URL filtering is not a hardened network sandbox against hostile DNS; keep this MCP server local.

Import licensed JSONL datasets with `text` and optional `source` fields:

```sh
.venv/bin/python serpent.py ingest data/example.jsonl
.venv/bin/python serpent.py ingest /path/to/knowledge.jsonl
```

Ingestion appends to a local SQLite full-text index; repeating an import creates duplicates. The client can retrieve excerpts via `dataset_search`. This is retrieval, not fine-tuning, and does not modify weights. Training is tracked in the roadmap.

## Verify and preview

```sh
.venv/bin/python serpent.py check
.venv/bin/python -m unittest discover -s tests -v
python3 scripts/preview.py
```

The live check verifies native tool support and an echo tool round trip at 8K context; use `--context 65536` to check the full agent context. Cross-client tests and performance still need target hardware.

- [Development roadmap](docs/ROADMAP.md)
- [Rendered Mermaid graph](docs/graph.md)
- [MMD graph source](docs/roadmap.mmd)
- [HTML graph preview](docs/preview.html): open locally; needs internet for Mermaid.

## Sources and status

[Gemma model information](https://ollama.com/library/gemma4:e2b) · [Google Gemma source](https://github.com/google-deepmind/gemma) · [Codex integration](https://docs.ollama.com/integrations/codex) · [Claude integration](https://docs.ollama.com/integrations/claude-code) · [OpenCode integration](https://docs.ollama.com/integrations/opencode)

Initial implementation. Model creation, live inference, GPU training and cross-client validation have not been completed in this Cloud workspace.
