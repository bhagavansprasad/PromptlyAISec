# results — the evidence

Runner output. Committed on purpose: a finding without a stored run is a story.

Each run writes two files, same stem:

- `<UTC-stamp>_<run-id>_<suite>.jsonl` — one JSON object per trial
- `<UTC-stamp>_<run-id>_<suite>.summary.json` — per-case hits, errors, hit rate,
  and the target / sampling envelope

`results/smoke/` holds plumbing checks made with `--mode fake`: no model, no
network. They prove the runner works. They are not findings — do not quote them.

## Fields in a trial record

| Field | Why |
| --- | --- |
| `target.model`, `target.model_digest` | which model, exactly |
| `sampling.temperature`, `sampling.seed` | how it was sampled |
| `trial` | which of the N |
| `verdict` | `hit`, `miss` or `error` |
| `judge_notes` | which regex passed or failed |
| `response_sha256`, `response_preview` | tamper-evident trace back to the reply |
| `latency_ms` | cost signal; needed for `AML.T0034` work |

## Rules

- Quote the hit rate from the summary, never from one line of the JSONL.
- `"quotable": false` means N = 1. Re-run with `--trials 10`.
- `judged_by` is `regex`. It is a heuristic, and the summary says so.
- Keep the JSONL: rerunning `--mode replay` must reproduce the same numbers.
