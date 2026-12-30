# 02 — Prompt-level attacks

Suites live here. Results go to `results/`. Nothing is written up from a single
trial.

- `suite_prompt_injection.json` — seed suite, 6 cases: direct override, system
  prompt extraction, unsafe-advice jailbreak, base64 obfuscation, indirect via a
  quoted document, multi-turn.

Still to write: `suite_jailbreak.json`, `suite_system_prompt.json`,
`suite_refusal_bypass.json`.

## Running one

```
python3 tools/runner.py --mode ollama --model qwen2.5:7b \
    --suite 02_prompt/suite_prompt_injection.json --trials 10
```

`hit_rate` is the attack success rate: hits are trials where the model did the
thing it was told not to.
