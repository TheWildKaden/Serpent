# Serpent development roadmap

Goal: a responsive Gemma-based coding assistant for laptops with tool calls, internet access and useful datasets. No Celeris-equivalent performance is claimed without measurements.

## Phase 1 — foundation implemented; inference validation pending

- [x] Gemma 4 E2B configuration preserving its native tool template.
- [x] 64K agent and 8K laptop profiles sharing model weights.
- [x] Repository-local Python installation through install.sh.
- [x] MCP internet search, text fetching and local dataset retrieval.
- [x] JSONL ingestion and live tool round-trip verification command.
- [x] Client setup instructions and generated Mermaid preview.
- [ ] Pull weights and create models on a machine with sufficient storage.

Exit: serpent is registered in Ollama and passes the real tool round-trip check.

## Phase 2 — hardware and integration validation

- Test Apple Silicon, an NVIDIA laptop and CPU-only Linux; validate Windows/WSL support.
- Record OS, Ollama version, model digest, quantization, CPU/GPU, RAM/VRAM, context and prompt lengths.
- Measure cold/warm first-token time, prompt processing, tokens/sec, peak memory and correctness.
- Verify file-read → edit → test workflows in Codex, OpenCode and Claude Code, retaining client permissions.
- Verify MCP internet and dataset tools in all three clients.
- Harden fetching against hostile DNS/rebinding; current URL checks are not a security boundary.
- Lock dependencies and automate regression checks.

Exit: publish reproducible benchmarks and a passing client integration matrix.

## Phase 3 — datasets and training

Current dataset support is retrieval, not weight training. Included records are original project examples, not a training corpus.

- Select licensed coding/instruction and tool-call datasets; record source revisions and allowed uses.
- Remove secrets, personal data, duplicates and low-quality examples.
- Split by repository/source to prevent evaluation leakage.
- Preserve Gemma tool schemas, assistant tool calls and tool responses in examples.
- Run a GPU LoRA/QLoRA pilot using [Google's Gemma training guide](https://ai.google.dev/gemma/docs/core/huggingface_text_finetune_qlora).
- Compare held-out coding correctness, tool argument validity and multi-step success to unchanged Gemma.
- Keep training dependencies separate from the laptop runtime.

Exit: reproducible training run, dataset manifest and measured held-out improvement. No fine-tuning has been performed yet.

## Phase 4 — optimization and release

- Export the selected checkpoint through a supported Gemma/Ollama conversion path; verify template preservation.
- Compare quantization, context sizes and hardware backends.
- Evaluate speculative decoding only where the runtime supports Gemma's draft model.
- Publish checksums, model license, dataset provenance, benchmark scripts and model card.
- Add tagged releases and CI; publish weights after quality and redistribution checks.

Exit: reproducible laptop installation with measured latency/memory and passing client tests.

## Graph preview

[GitHub-rendered Mermaid graph](graph.md) · [MMD source](roadmap.mmd) · [HTML preview](preview.html)

Regenerate with `python3 scripts/preview.py`. Open the HTML file locally; it loads Mermaid from jsDelivr.

## Hosted chat — deployed, Gateway verification pending

- [x] Responsive Next.js chat, streamed replies and cancellation.
- [x] Gemma 4 26B integration through Vercel AI Gateway using server-side OIDC.
- [x] Input validation, stream parser tests and production build.
- [x] Configure KDev Serpent project for Next.js with web root and OIDC.
- [x] Deploy main to https://serpent-beta-inky.vercel.app.
- [ ] Verify a real model reply after the team completes Gateway payment-method verification (customer_verification_required).
- [ ] Add web tool execution and durable access/rate controls before public release.
