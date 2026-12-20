#!/usr/bin/env python3
"""The measured runs: Claude proposes, the kernel judges, proofloop keeps the record.

    ./la run A                      Part A, the default model
    ./la run B S                    several parts
    ./la run C-named --model claude-sonnet-5-5
    ./la run la-07-det-product      one challenge
    ./la run A --again              run again what already has a run (both are kept)

Parts: A (claims over ℤ), B (the determinant over ℕ), S (stretch), C-named, C-anon, C (both), all.

Each challenge gets a fresh headless Claude Code session with read-only tools and no settings from
this machine (see proofloop's agent.py). It never sees this repository: proofloop runs it from its
own folder, so PLAN.md, the hypotheses and degenerate/ stay out of its sight. Keep it that way.

This script refuses to start unless the preflight passed and the specs are locked. It never deletes
or replaces a run: a second run of the same challenge and model is kept beside the first, and
tools/collect.py reports both.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys

from _common import (PINS, git_head, import_proofloop, load_challenge, load_env, names_in,
                     proofloop_dir, require_lock, require_preflight, spec_hashes)


def claude_version() -> str | None:
    exe = shutil.which(os.environ.get("PROOFLOOP_CLAUDE", "claude").split()[0])
    if not exe:
        return None
    try:
        return subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return None


def earlier_runs(root, model: str, name: str) -> list:
    folder = root / "bench" / model / "runs" / name
    return sorted(p for p in folder.iterdir() if p.is_dir()) if folder.is_dir() else []


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", nargs="+", help="parts or challenge names")
    parser.add_argument("--model", default=os.environ.get("LA_MODEL", "claude-opus-5-5"))
    parser.add_argument("--effort", default=os.environ.get("LA_EFFORT", "high"))
    parser.add_argument("--rounds", type=int, default=int(os.environ.get("LA_ROUNDS", "12")))
    parser.add_argument("--again", action="store_true", help="also run challenges that already have a run")
    args = parser.parse_args()

    antt, _, loop, _ = import_proofloop()
    require_preflight()
    lock = require_lock()
    tools = antt.Toolchain.find()
    root = proofloop_dir()
    head = git_head(root)
    if head != PINS["proofloop_commit"]:
        print(f"warning: proofloop is at {head}, not the pinned {PINS['proofloop_commit']}", file=sys.stderr)
    if not shutil.which(os.environ.get("PROOFLOOP_CLAUDE", "claude").split()[0]):
        print("error: the `claude` command is not on PATH. Install Claude Code and sign in first.", file=sys.stderr)
        return 2

    names: list[str] = []
    for selector in args.what:
        names += [n for n in names_in(selector) if n not in names]
    version = claude_version()
    summary = []
    for name in names:
        before = earlier_runs(root, args.model, name)
        if before and not args.again:
            print(f"skip  {name}: {len(before)} run(s) already recorded for {args.model} (use --again to add one)")
            continue
        challenge = load_challenge(name)
        started = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        result = loop.run(challenge, tools, args.model, args.effort, args.rounds, bench=True)
        sidecar = {
            "challenge": name,
            "model": args.model,
            "effort": args.effort,
            "rounds_cap": args.rounds,
            "started_at": started,
            "run_number_for_this_model": len(before) + 1,
            "outcome": result.outcome,
            "rounds_used": len(result.rounds),
            "spec_at_run_time": spec_hashes(name),
            "spec_was_the_locked_one": lock["challenges"].get(name) == spec_hashes(name),
            "rattle_commit": tools.rattle_commit,
            "proofloop_commit": head,
            "claude_code_version": version,
        }
        if result.run_dir is not None:
            (result.run_dir / "la-run.json").write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
        summary.append((name, result.outcome, len(result.rounds)))

    if summary:
        print("\nThis session:")
        for name, outcome, rounds in summary:
            print(f"  {name:<28} {outcome:<9} {rounds} round(s)")
        print("\nNext: ./la collect")
    return 0


if __name__ == "__main__":
    sys.exit(main())
