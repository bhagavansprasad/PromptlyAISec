# PromptlyAISec

Self-study workspace for AI security red teaming.

The path is in [`PLAN.md`](PLAN.md). The map of the domain is in
[`00_foundations/00_map.md`](00_foundations/00_map.md).
The previous rough notes are kept verbatim in
[`archive/README.original.md`](archive/README.original.md).

## Layout

| Path | What it holds |
| --- | --- |
| `00_foundations/` | The map: ATLAS, ATT&CK, OWASP LLM Top 10, NIST AI 100-2 |
| `10_lab/` | Lab setup, model pinning, target applications |
| `20_prompt/` | Prompt suites and their results |
| `30_rag_agent/` | RAG, agentic and MCP attack notes |
| `40_classic_ml/` | Adversarial examples, poisoning, extraction, membership inference |
| `50_infra_chain/` | Recon, secrets, dependencies, model artefacts, key lifecycle |
| `60_exam/` | 24h attack + 24h report simulation, and the report template |
| `70_reading/` | Reading notes and the technique log |
| `tools/` | `runner.py` — the reproducibility runner |
| `results/` | Runner output (JSONL + summary): the evidence |
| `archive/` | Superseded notes, kept verbatim |

## Start here

1. Read `PLAN.md` — the eight phases and the rules.
2. Read `00_foundations/00_map.md` — the vocabulary everything else uses.
3. Verify the runner works, offline, with no model installed:

   ```
   python3 tools/runner.py --mode fake \
       --suite 20_prompt/suite_prompt_injection.json \
       --trials 2 --out results/smoke
   ```

## The one rule

A finding is a number, not an anecdote. Every result note carries the ATLAS
technique ID, N runs, hit rate, temperature, seed and model digest. A note
with N = 1 is not quotable.