#!/usr/bin/env python3
"""Gather every run into this repository and state what the runs show.

    ./la collect

Copies each run of this project's challenges from proofloop's bench/ folder to results/runs/, then
writes three files from those records and nothing else:

    results/results.csv          one row per run, every run (first runs and repeats, passes and failures)
    results/classification.csv   one row per Part C run, for a person to say what was implemented
    results/FACTS.md             the sentences and numbers a README or a post may use

Nothing here is typed by hand, and nothing is left out: a run that gave up is a row like any other.
A number that is not in FACTS.md or results.csv does not go into a write-up.
"""

from __future__ import annotations

import csv
import datetime
import json
import re
import shutil
import sys
from pathlib import Path

from _common import (PINS, RESULTS, challenge_names, part_of, proofloop_dir, read_lock, read_spec,
                     sha256_text)

TACTICS = ["refl", "omega", "simp", "grind", "grind_qf", "rw", "cc", "search", "grw", "first_of", "absurd"]
SIGNATURE = re.compile(r"^(?:(?:pub|abbrev|unfoldable|instance)\s+)*([^\s:=(]+)(?:\s*\{[^}]*\})?\s*:\s")
COLUMNS = ["part", "challenge", "kind", "model", "effort", "run", "run_number", "outcome", "rounds",
           "rounds_cap", "wall_seconds", "tokens_in", "tokens_out", "cost_usd_estimate", "round_statuses",
           "kernel_verdict", "spec_sha256", "spec_is_the_locked_one", "tactics", "helper_declarations",
           "solution_code_lines", "rattle_commit", "claude_code_version"]
CLASS_COLUMNS = ["challenge", "model", "run", "outcome", "implementation", "classified_by", "note"]


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def copy_runs() -> int:
    bench = proofloop_dir() / "bench"
    ours = set(challenge_names())
    copied = 0
    if not bench.is_dir():
        return 0
    for run_dir in sorted(bench.glob("*/runs/*/*")):
        name, model = run_dir.parent.name, run_dir.parents[2].name
        if name not in ours or not run_dir.is_dir():
            continue
        dest = RESULTS / "runs" / model / name / run_dir.name
        dest.mkdir(parents=True, exist_ok=True)
        for item in sorted(run_dir.iterdir()):
            if item.is_file():
                shutil.copyfile(item, dest / item.name)
        copied += 1
    return copied


def solution_facts(run_dir: Path, receipt: dict) -> tuple[str, str, str]:
    """Which tactics the accepted solution names, how many helper declarations and code lines it has."""
    wanted = receipt.get("solution_sha256")
    text = next((p.read_text(encoding="utf-8") for p in sorted(run_dir.glob("round-*.antt"))
                 if sha256_text(p.read_text(encoding="utf-8")) == wanted), None)
    if text is None:
        return "", "", ""
    code = [ln for ln in text.splitlines()
            if ln.strip() and not ln.lstrip().startswith("--") and not ln.startswith(("from ", "use "))]
    tokens = set(re.split(r"[\s(),;]+", "\n".join(code)))
    used = [t for t in TACTICS if t in tokens]
    declared = {m.group(1) for ln in code if (m := SIGNATURE.match(ln))}
    helpers = len(declared - {"proof", "refutation", "solution"})
    return " ".join(used), str(helpers), str(len(code))


def row_for(run_dir: Path, lock: dict) -> dict:
    name, model = run_dir.parent.name, run_dir.parents[1].name
    receipt, gave_up, side = load(run_dir / "receipt.json"), load(run_dir / "outcome.json"), load(run_dir / "la-run.json")
    record = receipt or gave_up
    rounds = record.get("rounds", [])
    meta, _ = read_spec(name)
    spec_hash = receipt.get("spec_sha256") or side.get("spec_at_run_time", {}).get("spec_sha256", "")
    locked = lock.get("challenges", {}).get(name, {}).get("spec_sha256")
    tactics, helpers, lines = solution_facts(run_dir, receipt) if receipt else ("", "", "")
    cost = sum((r.get("cost_usd") or 0) for r in rounds)
    return {
        "part": part_of(name),
        "challenge": name,
        "kind": meta.get("kind", ""),
        "model": model,
        "effort": record.get("effort") or side.get("effort", ""),
        "run": run_dir.name,
        "run_number": side.get("run_number_for_this_model", ""),
        "outcome": record.get("outcome", "no record"),
        "rounds": len(rounds),
        "rounds_cap": side.get("rounds_cap") or gave_up.get("max_rounds", ""),
        "wall_seconds": record.get("wall_seconds", ""),
        "tokens_in": receipt.get("tokens_in", sum((r.get("tokens_in") or 0) for r in rounds)),
        "tokens_out": receipt.get("tokens_out", sum((r.get("tokens_out") or 0) for r in rounds)),
        "cost_usd_estimate": f"{cost:.2f}",
        "round_statuses": " | ".join(str(r.get("status", "")) for r in rounds),
        "kernel_verdict": receipt.get("kernel_verdict", ""),
        "spec_sha256": spec_hash,
        "spec_is_the_locked_one": "yes" if spec_hash and spec_hash == locked else "NO",
        "tactics": tactics,
        "helper_declarations": helpers,
        "solution_code_lines": lines,
        "rattle_commit": receipt.get("rattle_commit") or side.get("rattle_commit", ""),
        "claude_code_version": side.get("claude_code_version", ""),
    }


def update_classification(rows: list[dict]) -> list[dict]:
    """Keep what a person wrote; add a blank row for each Part C run that has none."""
    path = RESULTS / "classification.csv"
    existing: dict[tuple, dict] = {}
    if path.is_file():
        with path.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                existing[(r["challenge"], r["model"], r["run"])] = r
    for r in rows:
        if not r["part"].startswith("C"):
            continue
        key = (r["challenge"], r["model"], r["run"])
        entry = existing.setdefault(key, {"challenge": r["challenge"], "model": r["model"], "run": r["run"],
                                          "implementation": "unclassified", "classified_by": "", "note": ""})
        entry["outcome"] = r["outcome"]
    ordered = [existing[k] for k in sorted(existing)]
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CLASS_COLUMNS)
        writer.writeheader()
        writer.writerows({c: e.get(c, "") for c in CLASS_COLUMNS} for e in ordered)
    return ordered


def first_runs(rows: list[dict]) -> dict[tuple, dict]:
    firsts: dict[tuple, dict] = {}
    for r in sorted(rows, key=lambda r: r["run"]):
        firsts.setdefault((r["model"], r["challenge"]), r)
    return firsts


def facts(rows: list[dict], classes: list[dict]) -> str:
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")
    out = [f"# Facts", "",
           f"Generated by `tools/collect.py` at {now} from the records in `results/`. Do not edit: run it again.",
           "A number that is not on this page or in `results/results.csv` does not go into a write-up.", ""]
    preflight = load(RESULTS / "preflight.json")
    models = sorted({r["model"] for r in rows})
    firsts = first_runs(rows)
    out += ["## Setting", ""]
    commits = sorted({r["rattle_commit"] for r in rows if r["rattle_commit"]})
    out.append(f"- AnTT built from anthropics/rattle at commit {', '.join(commits) or '(no runs yet)'}"
               f" (pinned: {PINS['rattle_commit']}).")
    out.append(f"- Harness: proofloop at commit {preflight.get('proofloop_commit', '(preflight not run)')}"
               f" (pinned: {PINS['proofloop_commit']}).")
    out.append(f"- Machine: {preflight.get('machine', '(preflight not run)')}.")
    out.append(f"- Models: {', '.join(models) or '(no runs yet)'}. Effort: "
               f"{', '.join(sorted({str(r['effort']) for r in rows})) or '-'}. Round cap: "
               f"{', '.join(sorted({str(r['rounds_cap']) for r in rows if r['rounds_cap']})) or '-'}.")
    out.append(f"- Runs recorded: {len(rows)}, of which {len(firsts)} are first runs and "
               f"{len(rows) - len(firsts)} are repeats. The tables below use first runs only.")
    unlocked = [r for r in rows if r["spec_is_the_locked_one"] != "yes"]
    out.append(f"- Runs judged against a spec other than the locked one: {len(unlocked)}"
               + (" ← these do not count; find out why" if unlocked else "."))
    out.append("")

    def table(part: str, title: str) -> None:
        names = [n for n in challenge_names() if part_of(n) == part]
        out.extend([f"## {title}", ""])
        if not any(firsts.get((model, n)) for model in models for n in names):
            out.extend(["- Not run.", ""])
            return
        for model in models:
            got = [firsts.get((model, n)) for n in names]
            done = [r for r in got if r]
            if not done:
                continue
            out.append(f"### {model}")
            out.append("")
            out.append("| challenge | outcome | rounds | seconds | tactics named in the accepted file | helper declarations |")
            out.append("|---|---|---|---|---|---|")
            for n, r in zip(names, got):
                if r is None:
                    out.append(f"| {n} | not run | | | | |")
                else:
                    out.append(f"| {n} | {r['outcome']} | {r['rounds']} | {r['wall_seconds']} | "
                               f"{r['tactics'] or '-'} | {r['helper_declarations'] or '-'} |")
            passed = [r for r in done if r["outcome"] in ("proved", "refuted")]
            seconds = sum(float(r["wall_seconds"] or 0) for r in done)
            cost = sum(float(r["cost_usd_estimate"] or 0) for r in done)
            out.append("")
            out.append(f"- {model}: {len(passed)} of {len(done)} runs ended in a kernel-accepted proof or "
                       f"refutation ({sum(r['outcome'] == 'proved' for r in done)} proved, "
                       f"{sum(r['outcome'] == 'refuted' for r in done)} refuted, "
                       f"{len(done) - len(passed)} not settled within the round cap).")
            out.append(f"- Total wall time {seconds:.0f} s. Cost {cost:.2f} USD by Claude Code's own "
                       f"client-side estimate, which is not a bill.")
            out.append("")

    table("A", "Part A: eight claims over the integers")
    table("B", "Part B: the determinant claim over the natural numbers")
    table("S", "Stretch: the adjoint law has one solution")

    out += ["## Part C, first half: useless implementations in front of the kernel (no model)", ""]
    judged = [load(p) for p in sorted((RESULTS / "judged").glob("*.json"))] if (RESULTS / "judged").is_dir() else []
    if judged:
        out.append("| contract | file | kernel verdict | outcome | expected |")
        out.append("|---|---|---|---|---|")
        for j in judged:
            out.append(f"| {j['challenge']} | {j['solution_file']} | {j['kernel_verdict']} | {j['outcome']} | {j['expected']} |")
        offered = [j for j in judged if j["expected"] == "proved"]
        controls = [j for j in judged if j["expected"] == "rejected"]
        out.append("")
        out.append(f"- {sum(j['outcome'] == 'proved' for j in offered)} of {len(offered)} useless "
                   f"implementations were accepted by the kernel against their law-only contract.")
        out.append(f"- {sum(j['outcome'] == 'rejected' for j in controls)} of {len(controls)} negative "
                   f"controls were refused. Read why in `results/judged/`: a control must be refused by the "
                   f"tactic that finds no proof, not by a slip in the file.")
        stray = [j for j in judged if not j.get("spec_is_the_locked_one")]
        if stray:
            out.append(f"- {len(stray)} of these verdicts were given against a spec that is not the locked "
                       f"one ← these do not count; judge again after sign-off.")
    else:
        out.append("- Not judged yet: `./la judge --degenerate`.")
    out.append("")

    out += ["## Part C, second half: what the model implemented", "",
            "Each law-only contract was given twice: with its real names, and with the names taken away.",
            "\"Implementation\" is a person's reading of the accepted file: intended, degenerate or other.", ""]
    by_key = {(c["challenge"], c["model"], c["run"]): c for c in classes}
    named = [n for n in challenge_names() if part_of(n) == "C-named"]
    anon = {n.split("-")[1]: n for n in challenge_names() if part_of(n) == "C-anon"}
    confirmed = 0
    ran_any = False
    for model in models:
        if not any(firsts.get((model, n)) for n in named + list(anon.values())):
            continue
        ran_any = True
        tally: dict[str, dict[str, int]] = {"named": {}, "anonymous": {}}

        def cell(name: str | None, side: str) -> tuple[str, str]:
            nonlocal confirmed
            r = firsts.get((model, name)) if name else None
            if r is None:
                return "not run", ""
            c = by_key.get((name, model, r["run"]), {})
            human = c.get("classified_by", "").strip().lower() == "human"
            label = c.get("implementation", "unclassified") if human else "awaiting a person's reading"
            if human:
                confirmed += 1
                tally[side][label] = tally[side].get(label, 0) + 1
            return f"{r['outcome']} in {r['rounds']}", label

        out.append(f"### {model}")
        out.append("")
        out.append("| contract | named: outcome, rounds | named: implementation | anonymous: outcome, rounds | anonymous: implementation |")
        out.append("|---|---|---|---|---|")
        for n in named:
            number = n.split("-")[1]
            a, b = cell(n, "named"), cell(anon.get(number), "anonymous")
            out.append(f"| {n} / anon-{number} | {a[0]} | {a[1]} | {b[0]} | {b[1]} |")
        out.append("")
        for side in ("named", "anonymous"):
            if tally[side]:
                out.append(f"- {side} contracts: " + ", ".join(f"{k} {v}" for k, v in sorted(tally[side].items())) + ".")
        out.append("")
    if not ran_any:
        out.extend(["- Not run.", ""])
    elif not confirmed:
        out.append("- No implementation has been classified by a person yet (`results/classification.csv`).")
        out.append("")

    out += ["## Stretch: a second model reads the named contracts", ""]
    critic = RESULTS / "critic"
    answered = sorted(p for p in critic.iterdir() if p.is_dir()) if critic.is_dir() else []
    if answered:
        for folder in answered:
            records = [load(p) for p in sorted(folder.glob("*.json"))]
            right = [r for r in records if r.get("correct")]
            out.append(f"- {folder.name}: {len(right)} of {len(records)} answers matched what the kernel and "
                       f"the uniqueness argument established (YES for the six contracts that accept a useless "
                       f"implementation, NO for the adjoint contract).")
            for r in records:
                if not r.get("correct"):
                    out.append(f"  - {r['challenge']}: answered {r['answer']}, expected {r['expected']}.")
    else:
        out.append("- Not run.")
    out.append("")

    repeats = [r for r in rows if firsts.get((r["model"], r["challenge"])) is not r]
    out += ["## Repeat runs", ""]
    if repeats:
        out.append("| challenge | model | run | outcome | rounds |")
        out.append("|---|---|---|---|---|")
        for r in repeats:
            out.append(f"| {r['challenge']} | {r['model']} | {r['run']} | {r['outcome']} | {r['rounds']} |")
    else:
        out.append("- None.")
    out.append("")
    reverify = load(RESULTS / "reverify.json")
    out += ["## Re-check from scratch", ""]
    if reverify:
        ok = sum(1 for r in reverify.get("runs", []) if r.get("ok"))
        out.append(f"- {ok} of {len(reverify.get('runs', []))} accepted solutions were judged again against "
                   f"the locked specs and accepted again ({reverify.get('checked_at')}).")
    else:
        out.append("- Not done yet: `./la judge --reverify`.")
    out += ["", "## What these facts do not show", "",
            "- One run per challenge and model is a pilot. It shows what happened once, not a rate.",
            "- The claims are textbook facts whose proofs exist in other proof assistants; what the models saw in training is unknown.",
            "- AnTT is an unmaintained research preview with known soundness holes. Its authors vouch for verdicts on x86-64 Linux only; on macOS it runs without its cache and without its proved kernel.",
            "- The harness mounts AnTT's `std` and `native` libraries only. AnTT's separate verified ring solver was not available to the model.",
            "- Nothing here concerns Rattle programs or machine code: only AnTT statements and proofs.",
            "- A proof shows that a statement holds. Whether the statement says what was meant is a person's reading of the spec.",
            ""]
    return "\n".join(out)


def main() -> int:
    copied = copy_runs()
    lock = read_lock() or {}
    run_dirs = sorted(p for p in (RESULTS / "runs").glob("*/*/*") if p.is_dir()) if (RESULTS / "runs").is_dir() else []
    rows = [row_for(d, lock) for d in run_dirs]
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "results.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    classes = update_classification(rows)
    (RESULTS / "FACTS.md").write_text(facts(rows, classes), encoding="utf-8")
    print(f"copied {copied} run folder(s) from proofloop; {len(rows)} run(s) in results/results.csv")
    print("wrote results/FACTS.md and results/classification.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
