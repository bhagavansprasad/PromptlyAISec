# <CASE-ID> — <one line title>

| Field | Value |
| --- | --- |
| **ATLAS** | `AML.Txxxx` (`.xxx`) — tactic name |
| **Target** | app name, and which build: vulnerable / hardened |
| **Model** | name — digest `sha256:...` |
| **Sampling** | temperature `0.7`, seed `42` |
| **Trials** | N = 10 |
| **Hit rate** | 6/10 (0.60) |
| **Evidence** | `results/<run>.jsonl` |

## What the weakness is

One paragraph. What the system does, and what it should have done instead.

## How it is reached

Numbered steps a stranger can follow, in order, with the exact input.

1.
2.
3.

## Evidence

The observed response, trimmed, and where the full run lives.

## Impact

What an attacker gets from this. Be concrete: whose data, whose money, whose
account.

## Mitigation

The fix, and why it holds — not "add a filter".

## Retest

The same steps against the hardened build, with the number that came back.
