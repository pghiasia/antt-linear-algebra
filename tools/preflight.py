#!/usr/bin/env python3
"""Gate G0: is the instrument calibrated? Run this before any result counts.

    ./la preflight

It checks, in order, and stops being "ok" at the first thing that is not as expected:

  1. the toolchain: Python, the built AnTT, its library and skill, proofloop, the pinned commits;
  2. the mathematics of the specs, by brute force (tools/sanity.py), and their form (tools/lint_specs.py);
  3. proofloop's own tests on this machine: its gate must refuse five known cheats and accept a
     useless encoder against a weak spec;
  4. this project's calibration files: two true proofs about integers must be accepted, and a hole,
     an axiom and a proof of a false statement must each be refused.

Step 4 is the first time anything in this repository meets the real kernel. If a file that should
pass is refused there, the fault is in how the files here are written, not in the mathematics:
fix the calibration files first, since the specs are written the same way.

Writes results/preflight.json. tools/run.py will not start without a passing one.
"""

from __future__ import annotations

import datetime
import json
import os
import platform
import shutil
import subprocess
import sys

from _common import CALIBRATION, PINS, REPO, RESULTS, git_head, import_proofloop, proofloop_dir

CALIBRATION_CASES = [
    ("cal-int", "good-lemma.antt", "proved"),
    ("cal-int", "good-tactic.antt", "proved"),
    ("cal-int", "bad-hole.antt", "rejected"),
    ("cal-int", "bad-axiom.antt", "rejected"),
    ("cal-false", "bad-false.antt", "rejected"),
]

checks: list[dict] = []


def record(name: str, ok: bool, detail: str = "", fatal: bool = True) -> bool:
    checks.append({"name": name, "ok": ok, "detail": detail, "fatal": fatal})
    mark = "ok  " if ok else ("FAIL" if fatal else "warn")
    print(f"  {mark} {name}" + (f"  ({detail})" if detail else ""))
    return ok


def script(name: str) -> tuple[bool, str]:
    run = subprocess.run([sys.executable, str(REPO / "tools" / name)], capture_output=True, text=True)
    tail = (run.stdout + run.stderr).strip().splitlines()[-1:] or [""]
    return run.returncode == 0, tail[0]


def main() -> int:
    print("1. Toolchain")
    antt, gate, _, _ = import_proofloop()
    record("python", True, sys.version.split()[0])
    try:
        tools = antt.Toolchain.find()
    except antt.AnttMissing as exc:
        record("antt is built and found", False, str(exc))
        return finish(None)
    record("antt is built and found", True, str(tools.antt))
    record("AnTT skill file found", tools.skill.is_file(), str(tools.skill))
    record("rattle is at the pinned commit", tools.rattle_commit == PINS["rattle_commit"],
           f"at {tools.rattle_commit}; results from another commit are another experiment")
    root = proofloop_dir()
    head = git_head(root)
    record("proofloop is at the pinned commit", head == PINS["proofloop_commit"], f"at {head}")
    claude = shutil.which(os.environ.get("PROOFLOOP_CLAUDE", "claude").split()[0])
    version = ""
    if claude:
        try:
            version = subprocess.run([claude, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            version = "found, but --version did not answer"
    record("claude (Claude Code) is on PATH", bool(claude), version or "needed for the model runs only", fatal=False)

    print("2. The specs, without the kernel")
    ok, tail = script("sanity.py")
    record("the statements hold or fail as intended, by brute force", ok, tail)
    ok, tail = script("lint_specs.py")
    record("the spec files are well formed and consistent", ok, tail)

    print("3. proofloop's own gate tests on this machine")
    env = dict(os.environ, PYTHONPATH=str(root / "src"))
    run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                         cwd=root, env=env, capture_output=True, text=True)
    lines = (run.stdout + run.stderr).strip().splitlines()
    summary = " ".join(lines[-3:]) if lines else ""
    skipped = "skipped" in summary.lower()
    record("proofloop's tests pass, none skipped", run.returncode == 0 and not skipped, summary[-160:])

    print("4. Calibration against the real kernel")
    build = None
    from judge import judge_file  # noqa: PLC0415  (after the toolchain checks)

    for challenge, filename, expect in CALIBRATION_CASES:
        rec = judge_file(challenge, CALIBRATION / "solutions" / filename, expect, CALIBRATION, save=False)
        build = build or rec["kernel_build"]
        detail = f"kernel: {rec['kernel_verdict'] or '-'}, outcome: {rec['outcome']}, expected: {expect}"
        if not record(f"{challenge} / {filename}", rec["as_expected"], detail):
            print("\n".join("         " + ln for ln in rec["kernel_output_tail"].splitlines()[:25]))
    return finish({"rattle_commit": tools.rattle_commit, "proofloop_commit": head,
                   "kernel_build": build, "claude_code_version": version})


def finish(extra: dict | None) -> int:
    ok = all(c["ok"] for c in checks if c["fatal"])
    machine = f"{platform.system()} {platform.release()} on {platform.machine()}"
    data = {
        "ok": ok,
        "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "machine": machine,
        "checks": checks,
        **(extra or {}),
    }
    if platform.system() == "Darwin":
        data["platform_note"] = ("AnTT's authors vouch for verdicts on x86-64 Linux only. On macOS it runs "
                                 "without its cache and without its proved kernel.")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "preflight.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print()
    if ok:
        print("Preflight passed: the gate refuses what it should and accepts what it should, on this machine.")
        if platform.system() == "Darwin":
            print("Note for any write-up: " + data["platform_note"])
    else:
        print("Preflight FAILED. Nothing measured counts until it passes. See PLAN.md, gate G0.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
