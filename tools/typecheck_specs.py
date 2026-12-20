#!/usr/bin/env python3
"""Ask the kernel whether each spec is well formed, before anyone signs it off.

For every challenge this lays out the frozen harness, the spec and a solution that is one hole, and
runs `antt check --allow-holes`. A spec passes when nothing but that hole stands open. It then saves
what the kernel made of the statement (`antt print --standalone`) to results/statements/NAME.txt,
which is the text to read at sign-off: AnTT's own docs say to read that print, since the elaborator
decides what a text means.

    ./la typecheck            every challenge
    ./la typecheck la-07      the ones whose name starts so

Writes results/typecheck.json. tools/lock_specs.py will not lock a spec this has not passed.
"""

from __future__ import annotations

import datetime
import json
import re
import sys
import tempfile
from pathlib import Path

from _common import RESULTS, challenge_names, import_proofloop, load_challenge, spec_hashes

SPEC_ERROR = re.compile(r"^src/(Spec|Lib)\.antt:\d+:\d+: (?!warning|note)(\w+):", re.M)


def main() -> int:
    antt, _, _, workspace = import_proofloop()
    tools = antt.Toolchain.find()
    checker = antt.Checker(tools)
    wanted = sys.argv[1:]
    names = [n for n in challenge_names() if not wanted or any(n.startswith(w) for w in wanted)]
    out_path = RESULTS / "typecheck.json"
    previous = json.loads(out_path.read_text(encoding="utf-8")) if out_path.is_file() else {}
    record = previous.get("challenges", {})
    (RESULTS / "statements").mkdir(parents=True, exist_ok=True)
    failed = 0
    for name in names:
        ch = load_challenge(name)
        stub = workspace.SOLUTION_STUB[ch.kind]
        with tempfile.TemporaryDirectory(prefix=f"la-typecheck-{name}-") as tmp:
            work = Path(tmp) / "work"
            workspace.Workspace(work, ch, tools).write(stub)
            run = checker.check(work, allow_holes=True)
            errors = SPEC_ERROR.findall(run.text)
            ok = run.exit == 0 and not errors
            statement = checker.statement(work, ch.target) if ok else ""
        (RESULTS / "statements" / f"{name}.txt").write_text(
            statement.rstrip("\n") + "\n" if ok else f"(the kernel refused this spec)\n\n{run.text}\n",
            encoding="utf-8")
        record[name] = dict(spec_hashes(name), ok=ok, exit=run.exit, kind=ch.kind,
                            output_tail="" if ok else run.text[-3000:])
        print(f"  {'ok ' if ok else 'BAD'}  {name:<28} exit {run.exit}" + ("" if ok else "  ← see below"))
        if not ok:
            failed += 1
            print("\n".join("        " + ln for ln in run.text.splitlines()[:25]))
    every = challenge_names()
    data = {
        "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "rattle_commit": tools.rattle_commit,
        "ok": all(record.get(n, {}).get("ok") for n in every),
        "challenges": {n: record[n] for n in every if n in record},
    }
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\n{len(names) - failed} of {len(names)} specs are well formed. Statements: results/statements/")
    if failed:
        print("A refused spec may be fixed in its syntax only. Log every change in SPEC-CHANGES.md,")
        print("run ./la lint and ./la sanity again, and keep the meaning as it was.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
