# Plan — AI security red teaming, self-study

Eight phases, roughly one week each. Phases 3 and 4 can run in parallel.

The assumption: you already build the things that get attacked (agents, RAG,
MCP, gateways). The gap is offensive proof, reproducibility discipline, and
evidence-grade reporting.

## Rules that do not bend

1. **A finding is a number, not an anecdote.** Record ATLAS ID, N runs, hit
   rate, temperature, seed, model digest. N = 1 is rejected.
2. **Owned lab only.** No client systems, no live third-party targets. Put the
   scope statement at the top of every report.
3. **Pin the model.** The digest from `ollama show` / `/api/tags` goes in
   `10_lab/MODELS.md` and in every result note that quotes it.

---

## Phase 1 — Foundations (week 1)

Place the vocabulary: MITRE ATLAS (tactics → techniques → mitigations), how it
relates to MITRE ATT&CK, OWASP Top 10 for LLM Applications, NIST AI 100-2.

**Exit:** `00_foundations/00_map.md` written, every OWASP LLM risk citing at
least one ATLAS technique ID, in your own words.

## Phase 2 — Lab and reproducibility (week 1–2)

Local model endpoint (Ollama), pinned digest. The runner records temperature,
seed, model digest, trial number, verdict, and an N-trial hit rate.

**Exit:** the same experiment run twice produces the same stored number, and
no result anywhere is quoted from a single run. **Blocks Phase 3.**

## Phase 3 — Prompt-level attacks (week 2–3)

Direct and indirect prompt injection, system-prompt disclosure, jailbreak
families, encoding and obfuscation, refusal bypass. Tools: `garak`, `PyRIT`,
`promptfoo`.

**Exit:** each attack class has a hit rate, not a screenshot.

## Phase 4 — RAG, agentic and MCP attacks (week 3–5)

Poisoned retrieval, tool abuse, confused deputy, excessive agency on an
outbound action, MCP tool-description poisoning and rug-pull, unbounded
loop or cost, the "lethal trifecta" (private data + untrusted input + outbound
action).

**Exit:** each class demonstrated on the vulnerable build and blocked on the
hardened build, with the difference recorded. **Highest leverage.**

## Phase 5 — Classic ML attacks (week 5–6)

Adversarial examples (FGSM/PGD), data poisoning and backdoors, model
extraction, membership inference. Tools: IBM ART, `textattack`/`retext`.

**Exit:** two working demos plus notes that map each to an ATLAS ID.

## Phase 6 — Infrastructure, supply chain and keys (week 6)

Recon on your own lab only; secrets in container image layers and in git
history; a vulnerable pinned dependency; a model artefact pulled by a moving
tag; the safer defaults (safetensors over pickle, pinned digest,
`trust_remote_code` off). Key lifecycle: vault, rotation cadence, on leak →
drop and regenerate.

**Exit:** a checklist, and at least one own-lab finding per item.

## Phase 7 — Exam simulation (week 7)

One timed day attacking a target, one timed day writing the report.

**Exit:** someone who has never seen the lab can reproduce the finding from
`60_exam/` alone.

## Phase 8 — Consolidate (week 8)

Technique log, a reading note per technique tried, practice questions.

**Exit:** `70_reading/` populated, index current.

---

## Contents map

| Phase | Folder |
| --- | --- |
| 1 | `00_foundations/` |
| 2 | `10_lab/`, `tools/` |
| 3 | `20_prompt/` |
| 4 | `30_rag_agent/` |
| 5 | `40_classic_ml/` |
| 6 | `50_infra_chain/` |
| 7 | `60_exam/` |
| 8 | `70_reading/` |

Evidence from every phase lands in `results/`.
