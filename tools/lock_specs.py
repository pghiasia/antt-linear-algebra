#!/usr/bin/env python3
"""Freeze the specs once a person has read them.

    ./la lock status    what is locked, and what has changed since
    ./la lock verify    exit 1 unless every spec on disk is the one that was signed off
    ./la lock write     sign off: record the hash of every Spec.antt and challenge.json

`write` is for a person at a terminal. It refuses to run without one, and it refuses unless the
specs on disk are the ones the kernel last type-checked (results/typecheck.json). Everything that
produces a result checks the lock first, and every receipt carries the hash of the spec it was
judged against, so a spec edited after sign-off shows up twice.
"""

from __future__ import annotations

import datetime
import json
import sys

from _common import LOCK, RESULTS, challenge_names, die, lock_problems, read_lock, spec_hashes

PHRASE = "I have read every spec"


def status() -> int:
    lock = read_lock()
    locked = (lock or {}).get("challenges", {})
    print(f"{'challenge':<28} {'spec sha256':<14} state")
    for name in challenge_names():
        now = spec_hashes(name)
        was = locked.get(name)
        state = "not locked" if was is None else ("locked" if was == now else "CHANGED since sign-off")
        print(f"{name:<28} {now['spec_sha256'][:12]:<14} {state}")
    if lock:
        print(f"\nsigned off {lock.get('locked_at', '?')}")
    return 0


def verify() -> int:
    problems = lock_problems()
    if problems:
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"lock ok: {len(challenge_names())} specs are the ones that were signed off")
    return 0


def typecheck_vouches() -> list[str]:
    """Why the last kernel type-check does not cover the specs on disk; empty when it does."""
    path = RESULTS / "typecheck.json"
    if not path.is_file():
        return ["results/typecheck.json is missing: run `./la typecheck` first"]
    data = json.loads(path.read_text(encoding="utf-8"))
    checked = data.get("challenges", {})
    why = []
    for name in challenge_names():
        entry = checked.get(name)
        if entry is None:
            why.append(f"{name}: never type-checked")
        elif not entry.get("ok"):
            why.append(f"{name}: the kernel refused the spec")
        elif {k: entry.get(k) for k in ("spec_sha256", "meta_sha256")} != spec_hashes(name):
            why.append(f"{name}: edited since it was type-checked")
    return why


def write() -> int:
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        die("`write` is a person's sign-off and needs a terminal. If you are an AI agent: stop here and "
            "ask the person to read the specs and run this command themselves.", 1)
    why = typecheck_vouches()
    if why:
        print("Not locking, because the kernel has not type-checked these specs as they stand:")
        for w in why:
            print(f"  - {w}")
        return 1
    names = challenge_names()
    print(f"You are signing off {len(names)} specs. Each one is under 40 lines: challenges/*/Spec.antt.")
    print("What the kernel made of each statement is in results/statements/*.txt.")
    print("After this, a changed spec stops every run, and a result ties to the spec it was judged against.")
    typed = input(f'\nType "{PHRASE}" to lock: ').strip()
    if typed != PHRASE:
        print("Not locked.")
        return 1
    lock = {
        "locked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "signed_off_by": "a person at a terminal",
        "challenges": {name: spec_hashes(name) for name in names},
    }
    LOCK.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
    print(f"Locked {len(names)} specs in specs.lock. Commit it.")
    return 0


def main() -> int:
    command = sys.argv[1] if len(sys.argv) > 1 else "status"
    if command == "status":
        return status()
    if command == "verify":
        return verify()
    if command == "write":
        return write()
    die("usage: lock_specs.py status | verify | write")
    return 2


if __name__ == "__main__":
    sys.exit(main())
