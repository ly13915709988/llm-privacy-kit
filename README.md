# llm-privacy-kit

[English](README.md) | [中文](README.zh.md)

> **Privacy-protected LLM call chain: local-first + privy + judgeguard integrated.**
> A single CLI that chains local feature extraction → sharding+noise → cloud LLM → local restore → judge trust audit.

## Architecture

```
Sensitive Input
  → local-first: extract features (raw data stays local)
  → privy: split + noise + decoy shards
  → cloud LLM: per-shard inference (provider sees only fragments)
  → local aggregation: restore result
  → judgeguard: audit judge trustworthiness
  → final answer + confidence + audit report
```

## Quickstart

```bash
pip install -e .
llm-privacy-kit run -i "substance=methyl acrylate, temp=180, pressure=2.5"
```

## Features

- **Zero third-party deps** (optional: rich, openai)
- **Structured JSON logging** per stage with confidence scores
- **Composable**: use individual stages or the full pipeline
- **Honest**: outputs confidence intervals, not false guarantees

## Components

| Component | Role | Guarantee |
|---|---|---|
| local-first | Local feature extraction | Cloud never gets raw data |
| privy | Single-cloud sharding proxy | Raises reassembly cost |
| judgeguard | LLM-as-a-Judge auditor | Trust score for judge |

## License

MIT
