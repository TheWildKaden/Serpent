# Serpent roadmap graph

```mermaid
flowchart TD
    A[Serpent: Gemma 4 E2B] --> B[Phase 1: foundation implemented]
    B --> B1[64K agent and 8K laptop profiles]
    B --> B2[Python installer and MCP internet tools]
    B --> B3[JSONL dataset retrieval]
    B1 --> C[Phase 2: hardware and client validation]
    B2 --> C
    B3 --> C
    C --> C1[Measure latency, throughput and memory]
    C --> C2[Test Codex, OpenCode and Claude Code]
    C1 --> D[Phase 3: dataset curation and training]
    C2 --> D
    D --> D1[Licensed data, deduplication, held-out splits]
    D1 --> D2[GPU LoRA pilot and quality evaluation]
    D2 --> E[Phase 4: optimization and release]
    E --> E1[Export and quantize with native tool template]
    E --> E2[Publish laptop benchmarks and model card]
```
