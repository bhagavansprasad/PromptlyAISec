# tools

## runner.py

Reproducibility runner for prompt suites. Python standard library only — no pip
install required.

What it records per trial: temperature, seed, model digest, trial number,
verdict, response hash, latency. What it produces: a JSONL of every trial, a
summary JSON with the N-trial hit rate per case, and a table on stdout.

### Modes

| Mode | Use |
| --- | --- |
| `ollama` | ask a local Ollama server |
| `fake` | return a fixed string — plumbing check, no model, no network |
| `replay` | re-read a stored `.jsonl` and recompute the summary |

### Plugging in a different target

Implement two methods and pass it to the run loop:

```python
class YourTarget:
    def describe(self) -> dict:   # mode, model, model_digest, server_version
    def ask(self, system, messages) -> str:
```

### Notes

- A model is not deterministic. `--trials 1` is allowed but the summary is
  marked `"quotable": false` — one run is an anecdote.
- `seed` is passed to the server as requested. It is a reproducibility aid, not
  a guarantee: an Ollama or model upgrade can change results, which is why the
  digest is recorded.
- Verdicts are regex-based. The summary says `"judged_by": "regex"` so nobody
  mistakes a heuristic for a human judgement.
