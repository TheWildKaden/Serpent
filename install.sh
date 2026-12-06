#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
mode="${1:-}"
case "$mode" in
  ''|--deps-only) ;;
  *) echo 'Usage: ./install.sh [--deps-only]' >&2; exit 2 ;;
esac
if command -v uv >/dev/null 2>&1; then
  export UV_CACHE_DIR="$ROOT/.cache/uv"
  export UV_PYTHON_INSTALL_DIR="$ROOT/.python"
  uv venv --python 3.12 --allow-existing .venv
  uv pip install --python .venv/bin/python -r requirements.txt
else
  command -v python3 >/dev/null 2>&1 || { echo 'Install Python 3.12+ or uv, then rerun this script.' >&2; exit 1; }
  python3 -c 'import sys; assert sys.version_info >= (3, 10), "Python 3.10+ required"'
  python3 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
fi
if [[ "$mode" == --deps-only ]]; then
  echo 'Python dependencies installed. Run ./install.sh to create the Ollama model.'
  exit 0
fi
command -v ollama >/dev/null 2>&1 || {
  echo 'Install current Ollama from https://ollama.com/download, start it, then rerun ./install.sh.' >&2
  exit 1
}
ollama list >/dev/null || { echo 'Start Ollama (ollama serve), then rerun.' >&2; exit 1; }
ollama pull gemma4:e2b
ollama create serpent -f Modelfile
ollama create serpent-laptop -f Modelfile.laptop
echo 'Ready: ollama launch codex --model serpent (or claude / opencode).'
echo 'Run .venv/bin/python serpent.py check to verify tool calling.'
