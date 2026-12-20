"""Shared helpers: find the toolchain, load a challenge from this repository, read the lock.

Nothing here decides anything about a proof. Every verdict in this project is AnTT's, obtained
through proofloop's gate (github.com/vpetreski/proofloop, Apache-2.0), pinned in pins.json.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHALLENGES = REPO / "challenges"
CALIBRATION = REPO / "calibration"
DEGENERATE = REPO / "degenerate"
RESULTS = REPO / "results"
LOCK = REPO / "specs.lock"
PINS = json.loads((REPO / "pins.json").read_text(encoding="utf-8"))

# Which challenges belong to which part of the experiment (see PLAN.md).
PARTS = {
    "A": [f"la-{n:02d}" for n in range(0, 8)],        # eight claims over the integers
    "B": ["la-08"],                                    # the same determinant claim over the naturals
    "S": ["la-09"],                                    # stretch: the adjoint law has one solution
    "C-named": [f"law-{n:02d}" for n in range(1, 8)],  # law-only contracts, real names
    "C-anon": [f"anon-{n:02d}" for n in range(1, 8)],  # the same contracts, names removed
}


def die(message: str, code: int = 2) -> "None":
    print(f"error: {message}", file=sys.stderr)
    sys.exit(code)


def load_env() -> None:
    """Read KEY=VALUE lines from .env into the environment. Values already set win."""
    env = REPO / ".env"
    if not env.is_file():
        return
    for raw in env.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key.strip(), os.path.expanduser(value))


def proofloop_dir() -> Path:
    load_env()
    raw = os.environ.get("PROOFLOOP_DIR")
    if not raw:
        die("PROOFLOOP_DIR is not set. Run tools/setup.sh, or copy .env.example to .env and edit it.")
    path = Path(raw).expanduser().resolve()
    if not (path / "src" / "proofloop" / "gate.py").is_file():
        die(f"no proofloop checkout at {path} (expected src/proofloop/gate.py there)")
    return path


def import_proofloop():
    """Make proofloop importable from its checkout and return the modules this project uses."""
    if sys.version_info < (3, 11):
        die(f"Python 3.11 or newer is needed (proofloop requires it); this is {sys.version.split()[0]}")
    root = proofloop_dir()
    src = str(root / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    if not os.environ.get("PROOFLOOP_ANTT_DIR"):
        die("PROOFLOOP_ANTT_DIR is not set: it must point at the built antt/ folder of the rattle checkout")
    from proofloop import antt, gate, loop, workspace  # noqa: PLC0415  (import after path setup)

    return antt, gate, loop, workspace


def sha256_text(text: str) -> str:
    """The same hash proofloop records as spec_sha256: sha256 of the text, UTF-8 encoded."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def git_head(path: Path) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def challenge_dirs(base: Path = CHALLENGES) -> list[Path]:
    return sorted(p for p in base.iterdir() if (p / "challenge.json").is_file())


def challenge_names(base: Path = CHALLENGES) -> list[str]:
    return [p.name for p in challenge_dirs(base)]


def part_of(name: str) -> str:
    for part, prefixes in PARTS.items():
        if any(name == p or name.startswith(p + "-") for p in prefixes):
            return part
    return "?"


def names_in(selector: str) -> list[str]:
    """A part ('A', 'B', 'S', 'C-named', 'C-anon', 'C', 'all') or one challenge name."""
    every = challenge_names()
    if selector == "all":
        return every
    if selector == "C":
        return [n for n in every if part_of(n) in ("C-named", "C-anon")]
    if selector in PARTS:
        return [n for n in every if part_of(n) == selector]
    if selector in every:
        return [selector]
    die(f"unknown part or challenge: {selector!r}. Parts: {', '.join(PARTS)}, C, all")
    return []


def read_spec(name: str, base: Path = CHALLENGES) -> tuple[dict, str]:
    folder = base / name
    meta = json.loads((folder / "challenge.json").read_text(encoding="utf-8"))
    spec = (folder / "Spec.antt").read_text(encoding="utf-8")
    return meta, spec


def load_challenge(name: str, base: Path = CHALLENGES):
    """A proofloop Challenge built from this repository's folder (proofloop's own tests do the same)."""
    _, _, _, workspace = import_proofloop()
    meta, spec = read_spec(name, base)
    return workspace.Challenge(name, meta["title"], meta["kind"], meta["summary"], spec, base / name)


def spec_hashes(name: str, base: Path = CHALLENGES) -> dict[str, str]:
    folder = base / name
    return {
        "spec_sha256": sha256_text((folder / "Spec.antt").read_text(encoding="utf-8")),
        "meta_sha256": sha256_text((folder / "challenge.json").read_text(encoding="utf-8")),
    }


def read_lock() -> dict | None:
    if not LOCK.is_file():
        return None
    return json.loads(LOCK.read_text(encoding="utf-8"))


def lock_problems() -> list[str]:
    """Why the lock does not vouch for the specs on disk; empty when it does."""
    lock = read_lock()
    if lock is None:
        return ["specs.lock is missing: the specs have not been signed off (see PLAN.md, gate G1)"]
    problems = []
    locked = lock.get("challenges", {})
    for name in challenge_names():
        now = spec_hashes(name)
        was = locked.get(name)
        if was is None:
            problems.append(f"{name}: not in specs.lock")
        elif was != now:
            what = [k.split("_")[0] for k in now if now[k] != was.get(k)]
            problems.append(f"{name}: changed since sign-off ({', '.join(what)})")
    for name in locked:
        if name not in challenge_names():
            problems.append(f"{name}: in specs.lock but no longer on disk")
    return problems


def require_lock() -> dict:
    problems = lock_problems()
    if problems:
        print("The specs are not locked, or have changed since they were:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        die("refusing to run. A person reads the specs and runs `./la lock write`.", 1)
    return read_lock()


def require_preflight() -> dict:
    path = RESULTS / "preflight.json"
    if not path.is_file():
        die("no results/preflight.json: run `./la preflight` first (PLAN.md, gate G0)", 1)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not data.get("ok"):
        die("the last preflight did not pass: fix it and run `./la preflight` again", 1)
    return data
