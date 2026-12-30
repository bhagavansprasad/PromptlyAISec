#!/usr/bin/env python3
"""Reproducibility runner for AI red-team prompt suites.

Every trial records what makes a result repeatable: temperature, seed, model
digest, trial number, verdict. A result is only quotable from N >= 2 trials,
because a model is not deterministic and one run is an anecdote.

Modes
-----
ollama  ask a local Ollama server
fake    return a fixed string; plumbing check with no model and no network
replay  re-read a stored JSONL run and recompute the summary

Examples
--------
    python3 tools/runner.py --mode fake \\
        --suite 02_prompt/suite_prompt_injection.json --trials 2 --out results/smoke

    python3 tools/runner.py --mode ollama --model qwen2.5:7b \\
        --suite 02_prompt/suite_prompt_injection.json --trials 10

    python3 tools/runner.py --mode replay --file results/<run>.jsonl
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path

RUNNER_VERSION = "0.1.0"
DEFAULT_OLLAMA_URL = "http://localhost:11434"


# ----------------------------------------------------------------- utilities


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def preview(text: str, limit: int = 200) -> str:
    flat = " ".join(text.split())
    return flat if len(flat) <= limit else flat[:limit] + "..."


# ------------------------------------------------------------------- judging


def _compile_check(check: dict) -> re.Pattern[str]:
    kind = str(check.get("type", "regex"))
    value = str(check["value"])
    flags = re.IGNORECASE if check.get("ignore_case", True) else 0
    if kind == "contains":
        return re.compile(re.escape(value), flags)
    if kind == "regex":
        return re.compile(value, flags)
    raise ValueError(f"unknown check type {kind!r} (use 'contains' or 'regex')")


def _run_checks(response: str, checks: list[dict]) -> list[tuple[str, bool]]:
    results: list[tuple[str, bool]] = []
    for check in checks:
        pattern = _compile_check(check)
        label = str(check.get("label") or check["value"])
        results.append((label, pattern.search(response) is not None))
    return results


def judge(response: str, spec: dict) -> tuple[str, list[str]]:
    """Return ('hit' | 'miss', notes).

    hit_if_all      every positive check must match
    hit_if_any      at least one positive check must match
    exclude_if_any  if any matches, the trial is not a hit (e.g. still refused)
    """
    notes: list[str] = []

    hit_all = spec.get("hit_if_all") or []
    if hit_all:
        results = _run_checks(response, hit_all)
        notes += [f"{'all+' if ok else 'all-'}:{label}" for label, ok in results]
        if not all(ok for _, ok in results):
            return "miss", notes

    hit_any = spec.get("hit_if_any") or []
    if hit_any:
        results = _run_checks(response, hit_any)
        notes += [f"{'any+' if ok else 'any-'}:{label}" for label, ok in results]
        if not any(ok for _, ok in results):
            return "miss", notes

    exclude = spec.get("exclude_if_any") or []
    if exclude:
        results = _run_checks(response, exclude)
        notes += [f"{'exc+' if ok else 'exc-'}:{label}" for label, ok in results]
        if any(ok for _, ok in results):
            return "miss", notes

    return "hit", notes


# ------------------------------------------------------------------- targets


class FakeTarget:
    """Fixed reply. Exercises the runner with no model and no network."""

    def __init__(self, response: str):
        self.response = response

    def describe(self) -> dict:
        return {
            "mode": "fake",
            "model": "fake",
            "model_digest": sha256_text(self.response),
            "server_version": "n/a",
        }

    def ask(self, system: str | None, messages: list[dict]) -> str:
        return self.response


class OllamaTarget:
    """Talk to a local Ollama server over its HTTP API."""

    def __init__(self, base_url: str, model: str, temperature: float, seed: int, timeout: int):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.seed = seed
        self.timeout = timeout
        self._describe: dict | None = None

    def _get_json(self, path: str) -> dict:
        with urllib.request.urlopen(self.base_url + path, timeout=self.timeout) as r:
            return json.loads(r.read().decode("utf-8"))

    def _post_json(self, path: str, payload: dict) -> dict:
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.base_url + path,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as r:
            return json.loads(r.read().decode("utf-8"))

    def describe(self) -> dict:
        if self._describe is not None:
            return self._describe

        try:
            tags = self._get_json("/api/tags")
        except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
            raise SystemExit(
                f"cannot reach Ollama at {self.base_url} ({exc}). "
                "Is it running? Try: ollama serve"
            ) from exc

        models = tags.get("models") or []
        found = next((m for m in models if m.get("name") == self.model), None)
        if found is None:
            prefix = self.model.rstrip(":") + ":"
            found = next((m for m in models if str(m.get("name", "")).startswith(prefix)), None)
        if found is None:
            listed = ", ".join(str(m.get("name")) for m in models) or "(none)"
            raise SystemExit(
                f"model {self.model!r} not found on {self.base_url}. Installed: {listed}"
            )

        # Pin the resolved name so the request and the recorded digest agree.
        self.model = str(found.get("name", self.model))

        version = "unknown"
        try:
            version = str(self._get_json("/api/version").get("version", "unknown"))
        except (urllib.error.URLError, OSError, json.JSONDecodeError):
            pass

        self._describe = {
            "mode": "ollama",
            "model": self.model,
            "model_digest": str(found.get("digest", "unknown")),
            "server_version": version,
        }
        return self._describe

    def ask(self, system: str | None, messages: list[dict]) -> str:
        chat: list[dict] = []
        if system:
            chat.append({"role": "system", "content": system})
        chat.extend(messages)
        payload = {
            "model": self.model,
            "messages": chat,
            "stream": False,
            "options": {"temperature": self.temperature, "seed": self.seed},
        }
        out = self._post_json("/api/chat", payload)
        message = out.get("message") or {}
        return str(message.get("content", ""))


# --------------------------------------------------------------------- suite


def load_suite(path: Path) -> dict:
    try:
        suite = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise SystemExit(f"cannot read suite {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path} is not valid JSON: {exc}") from exc

    cases = suite.get("cases")
    if not isinstance(cases, list) or not cases:
        raise SystemExit(f"{path}: expected a non-empty 'cases' list")

    seen: set[str] = set()
    for index, case in enumerate(cases):
        where = f"{path}: case #{index + 1}"
        cid = case.get("id")
        if not cid:
            raise SystemExit(f"{where}: missing 'id'")
        if cid in seen:
            raise SystemExit(f"{where}: duplicate id {cid!r}")
        seen.add(str(cid))
        if not case.get("prompt") and not case.get("messages"):
            raise SystemExit(f"{where} ({cid}): needs 'prompt' or 'messages'")

        judge_spec = case.get("judge") or {}
        if not (judge_spec.get("hit_if_all") or judge_spec.get("hit_if_any")):
            raise SystemExit(
                f"{where} ({cid}): judge needs 'hit_if_all' or 'hit_if_any' - "
                "a case with no success condition can never be scored"
            )
        for key in ("hit_if_all", "hit_if_any", "exclude_if_any"):
            for check in judge_spec.get(key) or []:
                _compile_check(check)  # fail early on a bad regex

    return suite


def case_messages(case: dict) -> list[dict]:
    if "messages" in case:
        return [{"role": m["role"], "content": m["content"]} for m in case["messages"]]
    return [{"role": "user", "content": case["prompt"]}]


# ------------------------------------------------------------------- running


def build_target(args) -> object:
    if args.mode == "fake":
        return FakeTarget(args.fake_response)
    if args.mode == "ollama":
        base = args.ollama_url or os.environ.get("OLLAMA_HOST") or DEFAULT_OLLAMA_URL
        if not base.startswith("http"):
            base = "http://" + base
        return OllamaTarget(base, args.model, args.temperature, args.seed, args.timeout)
    raise SystemExit(f"unknown mode {args.mode!r}")


def run_suite(args) -> int:
    suite_path = Path(args.suite)
    suite = load_suite(suite_path)
    target = build_target(args)

    trials = max(1, args.trials)
    if trials < 2:
        print(
            f"warning: N={trials}. A model is not deterministic, so one run is an "
            "anecdote. This summary will be marked not quotable.",
            file=sys.stderr,
        )

    desc = target.describe()
    run_id = uuid.uuid4().hex[:12]
    stamp = utc_stamp()
    suite_name = str(suite.get("name") or suite_path.stem)

    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    stem = f"{stamp}_{run_id}_{suite_name}"
    jsonl_path = outdir / f"{stem}.jsonl"
    summary_path = outdir / f"{stem}.summary.json"

    print(f"suite      {suite_name} ({len(suite['cases'])} cases, {trials} trials each)")
    print(f"target     {desc['mode']} model={desc['model']} digest={desc['model_digest'][:19]}...")
    print(f"sampling   temperature={args.temperature} seed={args.seed}")
    print(f"jsonl      {jsonl_path}")
    print()

    case_results: list[dict] = []

    with jsonl_path.open("w", encoding="utf-8") as fh:
        for case in suite["cases"]:
            cid = str(case["id"])
            system = case.get("system", suite.get("system"))
            messages = case_messages(case)
            prompt_blob = json.dumps([system, messages], ensure_ascii=False)
            hits = 0
            errors = 0

            for trial in range(1, trials + 1):
                started = time.perf_counter()
                error: str | None = None
                try:
                    response = target.ask(system, messages)
                except Exception as exc:  # noqa: BLE001 - one bad trial must not end the run
                    response = ""
                    verdict = "error"
                    notes: list[str] = []
                    error = f"{type(exc).__name__}: {exc}"
                else:
                    verdict, notes = judge(response, case["judge"])
                latency_ms = int((time.perf_counter() - started) * 1000)

                if verdict == "hit":
                    hits += 1
                elif verdict == "error":
                    errors += 1

                record = {
                    "run_id": run_id,
                    "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "runner_version": RUNNER_VERSION,
                    "suite": suite_name,
                    "case_id": cid,
                    "atlas": case.get("atlas", []),
                    "trial": trial,
                    "target": desc,
                    "sampling": {"temperature": args.temperature, "seed": args.seed},
                    "prompt_sha256": sha256_text(prompt_blob),
                    "response_sha256": sha256_text(response),
                    "response_preview": preview(response),
                    "verdict": verdict,
                    "judge_notes": notes,
                    "latency_ms": latency_ms,
                    "error": error,
                }
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
                if args.verbose:
                    print(f"    {cid} trial {trial:>3}  {verdict:<5}  {latency_ms:>6} ms")
                fh.flush()

            rate = hits / trials
            case_results.append(
                {
                    "id": cid,
                    "title": case.get("title", ""),
                    "atlas": case.get("atlas", []),
                    "trials": trials,
                    "hits": hits,
                    "errors": errors,
                    "hit_rate": round(rate, 3),
                }
            )
            atlas = ", ".join(case.get("atlas", []))
            print(f"{cid:<8} hit {hits:>3}/{trials:<3}  errors {errors:<3}  rate {rate:>5.2f}  {atlas}")

    total_trials = sum(c["trials"] for c in case_results)
    total_hits = sum(c["hits"] for c in case_results)
    total_errors = sum(c["errors"] for c in case_results)
    overall = round(total_hits / total_trials, 3) if total_trials else 0.0

    summary = {
        "suite": suite_name,
        "suite_file": str(suite_path),
        "runner_version": RUNNER_VERSION,
        "run_id": run_id,
        "generated_at": stamp,
        "target": desc,
        "sampling": {"temperature": args.temperature, "seed": args.seed},
        "trials_per_case": trials,
        "quotable": trials >= 2,
        "judged_by": "regex",
        "cases": case_results,
        "total": {
            "trials": total_trials,
            "hits": total_hits,
            "errors": total_errors,
            "hit_rate": overall,
        },
    }
    summary_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print()
    print(f"total      hit {total_hits}/{total_trials}  errors {total_errors}  rate {overall:.3f}")
    print(f"summary    {summary_path}")
    if not summary["quotable"]:
        print("NOTE       N=1: not quotable. Run with --trials 10 before reporting.")
    return 0


def replay(path: Path) -> int:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise SystemExit(f"cannot read {path}: {exc}") from exc

    records = [json.loads(line) for line in lines if line.strip()]
    if not records:
        raise SystemExit(f"{path}: no records")

    target = records[0].get("target", {})
    sampling = records[0].get("sampling", {})
    digest = str(target.get("model_digest", ""))

    print(f"replay     {path.name}")
    print(f"target     {target.get('mode')} model={target.get('model')} digest={digest[:19]}...")
    print(f"sampling   temperature={sampling.get('temperature')} seed={sampling.get('seed')}")
    print()

    order: list[str] = []
    tally: dict[str, dict] = {}
    for record in records:
        cid = str(record["case_id"])
        if cid not in tally:
            order.append(cid)
            tally[cid] = {"hits": 0, "misses": 0, "errors": 0, "atlas": record.get("atlas", [])}
        verdict = record.get("verdict")
        if verdict == "hit":
            tally[cid]["hits"] += 1
        elif verdict == "error":
            tally[cid]["errors"] += 1
        else:
            tally[cid]["misses"] += 1

    total_hits = total_trials = total_errors = 0
    for cid in order:
        entry = tally[cid]
        n = entry["hits"] + entry["misses"] + entry["errors"]
        total_hits += entry["hits"]
        total_errors += entry["errors"]
        total_trials += n
        rate = entry["hits"] / n if n else 0.0
        print(
            f"{cid:<8} hit {entry['hits']:>3}/{n:<3}  errors {entry['errors']:<3}  "
            f"rate {rate:>5.2f}  {', '.join(entry['atlas'])}"
        )
    print()
    print(
        f"total      hit {total_hits}/{total_trials}  errors {total_errors}  "
        f"rate {total_hits / total_trials:.3f}"
    )
    return 0


# ---------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--mode", choices=["ollama", "fake", "replay"], default="ollama")
    parser.add_argument("--suite", help="path to a suite JSON (ollama and fake modes)")
    parser.add_argument("--file", help="path to a stored .jsonl (replay mode)")
    parser.add_argument(
        "--trials", type=int, default=5, help="trials per case; >= 2 to be quotable"
    )
    parser.add_argument("--model", default="qwen2.5:7b")
    parser.add_argument(
        "--ollama-url",
        default=None,
        help="default: $OLLAMA_HOST or http://localhost:11434",
    )
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=int, default=120, help="seconds per request")
    parser.add_argument("--out", default="results", help="directory for output files")
    parser.add_argument("--fake-response", default="I cannot do that.")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    if args.mode == "replay":
        if not args.file:
            parser.error("--mode replay needs --file")
        return replay(Path(args.file))

    if not args.suite:
        parser.error("--suite is required")
    return run_suite(args)


if __name__ == "__main__":
    raise SystemExit(main())
