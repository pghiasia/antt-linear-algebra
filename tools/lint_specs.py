#!/usr/bin/env python3
"""Static checks on the spec files. No AnTT needed.

The spec is the one file that no kernel checks for meaning, so these checks guard the ways a spec
can drift without anyone noticing:

  1. every challenge has the files and fields the harness reads;
  2. a spec holds no hole, no axiom and no tactic call (a tactic in a statement may choose a value);
  3. a definition that appears in several specs is the same text in all of them;
  4. the natural-number determinant spec is the integer one with ℕ written for ℤ, and nothing else;
  5. each anonymous contract is its named twin after renaming, and nothing else;
  6. every spec is short enough to read in a minute.
"""

from __future__ import annotations

import json
import re
import sys

from _common import CALIBRATION, CHALLENGES, challenge_dirs

MAX_LINES = 40
TACTICS = {"rw", "rw⁻¹", "simp", "search", "grw", "cc", "omega", "grind", "grind_qf", "hlevel",
           "assumption", "reify", "first_of"}
FORBIDDEN_WORDS = {"axiom", "postulate", "unfold", "unfolding"}
MARKS = {"pub", "abbrev", "unfoldable", "record", "data", "instance", "pattern"}
WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

# How the anonymous twins are spelled. Keep in step with the specs if a contract is ever renamed.
GLOBAL_RENAME = {"V2": "Two", "M2": "Four", "MatEq": "Same", "A": "p", "B": "q", "u": "r", "v": "s", "w": "t"}
TWINS = {
    "law-01-dot-symmetric": ("anon-01", {"dot": "f", "symmetric": "law"}),
    "law-02-dot-additive": ("anon-02", {"dot": "f", "additive": "law", "vadd": "g"}),
    "law-03-transpose-twice": ("anon-03", {"transpose": "f", "involutive": "law"}),
    "law-04-trace-additive": ("anon-04", {"trace": "f", "additive": "law", "madd": "g"}),
    "law-05-product-transpose": ("anon-05", {"mul": "f", "reversed": "law", "transpose": "g"}),
    "law-06-det-product": ("anon-06", {"det": "f", "multiplicative": "law", "mul": "g"}),
    "law-07-adjoint": ("anon-07", {"transpose": "f", "adjoint": "law", "dot": "g", "mulvec": "h"}),
}
VARIES_BY_DESIGN = {"Claim", "Contract", "Adjoint"}

problems: list[str] = []


def bad(where: str, what: str) -> None:
    problems.append(f"{where}: {what}")


def code_lines(text: str) -> list[str]:
    return [ln for ln in text.splitlines() if not ln.lstrip().startswith("--")]


def blocks(text: str) -> dict[str, str]:
    """Declarations by name: each blank-line-separated block, comments dropped, imports skipped."""
    found: dict[str, str] = {}
    for chunk in re.split(r"\n\s*\n", text.strip()):
        lines = code_lines(chunk)
        if not lines or lines[0].startswith("from ") or lines[0].startswith("use "):
            continue
        words = [w for w in lines[0].split() if w not in MARKS]
        if words:
            found[words[0]] = "\n".join(lines)
    return found


def body(text: str) -> str:
    """Everything below the imports, comments and blank lines dropped."""
    lines = [ln for ln in code_lines(text) if ln.strip()]
    return "\n".join(ln for ln in lines if not ln.startswith("from ") and not ln.startswith("use "))


def rename(text: str, table: dict[str, str]) -> str:
    return WORD.sub(lambda m: table.get(m.group(0), m.group(0)), text)


def check_one(folder) -> str | None:
    name = folder.name
    meta_path, spec_path = folder / "challenge.json", folder / "Spec.antt"
    if not spec_path.is_file():
        bad(name, "no Spec.antt")
        return None
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        bad(name, f"challenge.json cannot be read: {exc}")
        return None
    for key in ("title", "kind", "summary"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            bad(name, f"challenge.json has no {key!r}")
    kind = meta.get("kind")
    if kind not in ("claim", "contract"):
        bad(name, f"kind is {kind!r}; the harness knows 'claim' and 'contract'")
    text = spec_path.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        bad(name, "Spec.antt does not end in a newline")
    if "\t" in text:
        bad(name, "Spec.antt holds a tab (AnTT's layout goes by spaces)")
    if any(ln != ln.rstrip() for ln in text.splitlines()):
        bad(name, "Spec.antt has trailing spaces")
    n = len(text.splitlines())
    if n > MAX_LINES:
        bad(name, f"Spec.antt is {n} lines; keep a spec under {MAX_LINES} so a person can read it whole")
    declared = blocks(text)
    target = "Claim" if kind == "claim" else "Contract"
    if target not in declared:
        bad(name, f"a {kind} spec must declare `{target}`")
    for line_no, line in enumerate(code_lines(text), 1):
        tokens = line.replace("(", " ").replace(")", " ").replace(",", " ").replace(";", " ").split()
        for tok in tokens:
            if tok.startswith("?") or tok.startswith("{!"):
                bad(name, f"a hole in a spec: {tok!r}")
            if tok in TACTICS:
                bad(name, f"the tactic `{tok}` in a spec: a tactic in a statement may choose a value")
            if tok in FORBIDDEN_WORDS:
                bad(name, f"`{tok}` in a spec: keep statements plain")
    return text


def main() -> int:
    specs: dict[str, str] = {}
    for folder in challenge_dirs(CHALLENGES):
        text = check_one(folder)
        if text is not None:
            specs[folder.name] = text
    if CALIBRATION.is_dir():
        for folder in challenge_dirs(CALIBRATION):
            check_one(folder)

    # 3. One definition, one text (named family; la-08 is compared after undoing its ℕ-for-ℤ swap).
    seen: dict[str, tuple[str, str]] = {}
    for name, text in specs.items():
        if name.startswith("anon-"):
            continue
        if name.startswith("la-08"):
            text = text.replace("N2", "M2").replace("ℕ", "ℤ")
        for decl, block in blocks(text).items():
            if decl in VARIES_BY_DESIGN:
                continue
            if decl in seen and seen[decl][1] != block:
                bad(name, f"`{decl}` differs from its text in {seen[decl][0]}")
            seen.setdefault(decl, (name, block))

    # 4. The natural-number twin: la-07 with N2 for M2 and ℕ for ℤ, and a different import line.
    seven = next((t for n, t in specs.items() if n.startswith("la-07")), None)
    eight = next((t for n, t in specs.items() if n.startswith("la-08")), None)
    if seven is None or eight is None:
        bad("la-07/la-08", "one of the two determinant specs is missing")
    elif body(seven).replace("M2", "N2").replace("ℤ", "ℕ") != body(eight):
        bad("la-08-det-naturals", "is not la-07 with ℕ written for ℤ: the two statements must match word for word")

    # 5. Each anonymous contract is its named twin after renaming.
    for named, (anon, ops) in TWINS.items():
        if named not in specs or anon not in specs:
            bad(named, f"the pair {named} / {anon} is incomplete")
            continue
        if rename(body(specs[named]), dict(GLOBAL_RENAME, **ops)) != body(specs[anon]):
            bad(anon, f"is not {named} after renaming: the two contracts must state the same law")
        named_imports = [ln for ln in specs[named].splitlines() if ln.startswith("from ")]
        anon_imports = [ln for ln in specs[anon].splitlines() if ln.startswith("from ")]
        if named_imports != anon_imports:
            bad(anon, f"imports differ from {named}")

    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"lint: {len(specs)} specs, no problems")
    return 0


if __name__ == "__main__":
    sys.exit(main())
