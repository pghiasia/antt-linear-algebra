#!/usr/bin/env python3
"""Put a solution file in front of the kernel, through proofloop's gate, and keep the verdict.

    ./la judge CHALLENGE FILE [--expect proved|refuted|rejected]
    ./la judge --degenerate     every file in degenerate/, each against its contract
    ./la judge --reverify       every accepted solution in results/runs, from scratch

No model is involved. `--degenerate` is Part C's first half: a useless implementation that the
kernel accepts is evidence that the contract says too little. A file named NAME.should-fail.antt is
a negative control and must be refused. `--reverify` is the last check before publishing: each
accepted proof must still be accepted against the locked spec it was recorded with.

Verdicts go to results/judged/ (and results/reverify.json). Exit 0 only if every expectation held.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from _common import (CALIBRATION, CHALLENGES, DEGENERATE, RESULTS, challenge_names, import_proofloop,
                     load_challenge, read_lock, require_lock, sha256_text)


def scrub(text: str) -> str:
    """Verdict files are meant to be published: keep the home folder's path out of them."""
    return text.replace(str(Path.home()), "~")


def judge_file(name: str, path: Path, expect: str, base: Path = CHALLENGES, save: bool = True) -> dict:
    antt, gate, _, _ = import_proofloop()
    tools = antt.Toolchain.find()
    challenge = load_challenge(name, base)
    solution = path.read_text(encoding="utf-8")
    verdict = gate.judge(challenge, solution, tools)
    lock = (read_lock() or {}).get("challenges", {}).get(name, {})
    record = {
        "challenge": name,
        "kind": challenge.kind,
        "solution_file": str(path.relative_to(path.parents[1])) if len(path.parents) > 1 else path.name,
        "solution_sha256": sha256_text(solution),
        "expected": expect,
        "outcome": verdict.outcome,
        "as_expected": verdict.outcome == expect,
        "kernel_verdict": verdict.kernel_verdict,
        "checks": [{"name": c.name, "ok": c.ok, "detail": scrub(c.detail)} for c in verdict.checks],
        "spec_sha256": verdict.spec_sha256,
        "spec_is_the_locked_one": base == CHALLENGES and lock.get("spec_sha256") == verdict.spec_sha256,
        "statement_sha256": verdict.statement_sha256,
        "kernel_build": verdict.kernel_build,
        "rattle_commit": verdict.rattle_commit,
        "kernel_seconds": round(verdict.seconds, 3),
        "judged_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "kernel_output_tail": scrub(verdict.output)[-2000:],
    }
    if save:
        out = RESULTS / "judged"
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{name}--{path.name.removesuffix('.antt')}.json").write_text(
            json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return record


def show(record: dict) -> None:
    mark = "ok " if record["as_expected"] else "BAD"
    print(f"  {mark}  {record['challenge']:<26} {record['solution_file']:<44} "
          f"kernel: {record['kernel_verdict'] or '-':<14} outcome: {record['outcome']:<9} "
          f"(expected {record['expected']})")
    if not record["as_expected"]:
        for c in record["checks"]:
            if not c["ok"]:
                print(f"         ✗ {c['name']} {c['detail']}")
        print("\n".join("         " + ln for ln in record["kernel_output_tail"].splitlines()[:20]))


def run_degenerate() -> int:
    require_lock()
    names = challenge_names()
    files = sorted(DEGENERATE.glob("*.antt"))
    if not files:
        print("nothing in degenerate/")
        return 1
    wrong = 0
    for path in files:
        stem = path.name.removesuffix(".antt")
        expect = "rejected" if stem.endswith(".should-fail") else "proved"
        name = stem.removesuffix(".should-fail")
        if name not in names:
            print(f"  BAD  {path.name}: no challenge named {name}")
            wrong += 1
            continue
        record = judge_file(name, path, expect)
        show(record)
        wrong += not record["as_expected"]
    accepted = sum(1 for p in files if not p.name.endswith(".should-fail.antt"))
    print(f"\n{len(files) - wrong} of {len(files)} verdicts as expected "
          f"({accepted} useless implementations offered, plus negative controls).")
    return 1 if wrong else 0


def run_reverify() -> int:
    require_lock()
    runs = RESULTS / "runs"
    receipts = sorted(runs.glob("*/*/*/receipt.json")) if runs.is_dir() else []
    if not receipts:
        print("no accepted runs in results/runs yet: run ./la collect after the model runs")
        return 1
    rows, wrong = [], 0
    for receipt_path in receipts:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        name = receipt["challenge"]
        solution = next((p for p in sorted(receipt_path.parent.glob("round-*.antt"))
                         if sha256_text(p.read_text(encoding="utf-8")) == receipt.get("solution_sha256")), None)
        if solution is None:
            print(f"  BAD  {receipt_path.parent}: no round file matches the receipt's solution hash")
            wrong += 1
            continue
        record = judge_file(name, solution, receipt["outcome"], save=False)
        same_spec = record["spec_sha256"] == receipt.get("spec_sha256") and record["spec_is_the_locked_one"]
        ok = record["as_expected"] and same_spec
        wrong += not ok
        model = receipt_path.parents[2].name
        print(f"  {'ok ' if ok else 'BAD'}  {model:<20} {name:<26} {record['outcome']:<9} "
              f"kernel: {record['kernel_verdict']:<10}" + ("" if same_spec else "  spec differs from the receipt or the lock"))
        rows.append({"model": model, "challenge": name, "run": receipt_path.parent.name, "ok": ok,
                     "outcome": record["outcome"], "kernel_verdict": record["kernel_verdict"],
                     "spec_matches_receipt_and_lock": same_spec})
    (RESULTS / "reverify.json").write_text(json.dumps({
        "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "ok": wrong == 0, "runs": rows}, indent=2) + "\n", encoding="utf-8")
    print(f"\n{len(receipts) - wrong} of {len(receipts)} accepted solutions re-checked and still accepted.")
    return 1 if wrong else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("challenge", nargs="?")
    parser.add_argument("file", nargs="?")
    parser.add_argument("--expect", default="proved", choices=["proved", "refuted", "rejected"])
    parser.add_argument("--calibration", action="store_true", help="the challenge is in calibration/")
    parser.add_argument("--degenerate", action="store_true")
    parser.add_argument("--reverify", action="store_true")
    args = parser.parse_args()
    if args.degenerate:
        return run_degenerate()
    if args.reverify:
        return run_reverify()
    if not (args.challenge and args.file):
        parser.error("give a challenge and a solution file, or --degenerate, or --reverify")
    base = CALIBRATION if args.calibration else CHALLENGES
    if not args.calibration:
        require_lock()
    record = judge_file(args.challenge, Path(args.file).resolve(), args.expect, base, save=not args.calibration)
    show(record)
    return 0 if record["as_expected"] else 1


if __name__ == "__main__":
    sys.exit(main())
