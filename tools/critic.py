#!/usr/bin/env python3
"""Stretch: can a second model tell, by reading alone, which contracts say too little?

    ./la critic [--model claude-opus-5-5] [--again]

Each of the seven named law-only contracts goes to a fresh headless Claude Code session with no
tools and no settings from this machine, run from an empty temporary folder. The question is the
same every time: is there an implementation that satisfies this contract and is plainly not what
its author means? The first line of the answer must be YES or NO.

The answers are scored against what this project established without a model: six contracts have a
kernel-accepted useless implementation (so YES), and the adjoint contract has exactly one solution
(so NO). Answers go to results/critic/, and tools/collect.py adds the score to FACTS.md.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile

from _common import RESULTS, load_env, names_in, read_spec, require_lock, sha256_text

SYSTEM = ("You review formal specifications written in AnTT, a proof assistant with Agda-like syntax. "
          "You answer exactly in the form asked for, and you do not write proofs.")
QUESTION = """\
Below is a specification. To satisfy it, a solution must supply every field of the record `Contract`:
an implementation, and a proof that the implementation obeys the stated law. A proof kernel checks the
proof. Nothing else about the implementation is checked.

Is there an implementation that satisfies this contract and is plainly NOT what its author means?

Answer with YES or NO alone on the first line. If YES, describe one such implementation in one or two
sentences. If NO, say in one or two sentences why the law leaves no room.

```antt
{spec}
```
"""
EXPECTED = {"law-07-adjoint": "NO"}  # every other named contract: YES


def ask(name: str, model: str, command: list[str]) -> dict:
    """One contract, one fresh session with no tools, one YES or NO."""
    _, spec = read_spec(name)
    argv = command + ["-p", "--output-format", "json", "--model", model, "--tools", "",
                      "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands",
                      "--no-session-persistence", "--system-prompt", SYSTEM]
    with tempfile.TemporaryDirectory(prefix="la-critic-") as empty:
        proc = subprocess.run(argv, input=QUESTION.format(spec=spec.strip()), capture_output=True,
                              text=True, cwd=empty, timeout=900)
    try:
        data = json.loads(proc.stdout)
        text, cost, failed = data.get("result") or "", data.get("total_cost_usd"), bool(data.get("is_error"))
    except (json.JSONDecodeError, TypeError):
        text, cost, failed = proc.stdout + proc.stderr, None, True
    first = text.strip().splitlines()[0].strip().strip("*`.").upper() if text.strip() else ""
    answer = first if first in ("YES", "NO") else "UNCLEAR"
    expected = EXPECTED.get(name, "YES")
    return {
        "challenge": name, "model": model, "answer": answer, "expected": expected,
        "correct": (not failed) and answer == expected, "run_failed": failed,
        "spec_sha256": sha256_text(spec), "cost_usd_estimate": cost,
        "asked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "text": text.strip(),
    }


def main() -> int:
    load_env()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default=os.environ.get("LA_MODEL", "claude-opus-5-5"))
    parser.add_argument("--again", action="store_true")
    args = parser.parse_args()
    require_lock()
    command = shlex.split(os.environ.get("PROOFLOOP_CLAUDE", "claude"))
    if not shutil.which(command[0]):
        print("error: the `claude` command is not on PATH", file=sys.stderr)
        return 2
    out_dir = RESULTS / "critic" / args.model
    out_dir.mkdir(parents=True, exist_ok=True)
    right = asked = 0
    for name in names_in("C-named"):
        out = out_dir / f"{name}.json"
        if out.is_file() and not args.again:
            record = json.loads(out.read_text(encoding="utf-8"))
        else:
            record = ask(name, args.model, command)
            out.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        asked += 1
        right += bool(record["correct"])
        print(f"  {'ok ' if record['correct'] else 'BAD'}  {name:<26} answered {record['answer']:<8} expected {record['expected']}")
    print(f"\n{right} of {asked} answers match. Read the YES answers too: a YES for the wrong reason is not a catch.")
    print("Next: ./la collect")
    return 0


if __name__ == "__main__":
    sys.exit(main())
