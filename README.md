# Proved is not the same as correct: 2×2 linear algebra in AnTT

**In short.** A proof checker confirms that a proof fits a statement. It has no opinion on whether the
statement is the one you meant. This repository tests that gap on 2×2 matrices, using
[AnTT](https://github.com/anthropics/rattle/tree/main/antt), the proof assistant Anthropic released in
December 2026 beside its research language Rattle. Claude writes proofs of eight textbook facts and AnTT
judges them. Then a "determinant" that returns 1 for every matrix goes in front of the same checker,
against a spec that says only det (AB) = det A · det B.

The four parts:

1. **Can a model prove them?** Claude gets eight statements about vectors in ℤ² and 2×2 integer matrices,
   from "the dot product is symmetric" to "det (AB) = det A · det B". AnTT's kernel judges every attempt.
2. **Does the same sentence still mean the same thing?** The determinant statement again, word for word,
   over the natural numbers, where subtraction stops at zero.
3. **Do the laws pin down the operations?** Seven contracts that specify an operation by one algebraic law
   and nothing else. For six of them this repository holds a useless implementation (a determinant that is
   always 1, a transpose that does nothing) to put in front of the kernel. The seventh is a control: a law
   with exactly one solution.
4. **What does a model build when the contract is that loose?** The same seven contracts go to Claude
   twice, once with their real names and once with the names removed.

## Status

**No results yet.** The specs in `challenges/` are drafts until the kernel has type-checked them and a
person has signed them off (`specs.lock`). The plan, the hypotheses and the gates are in [PLAN.md](PLAN.md).
When there are results, this section is replaced by tables copied from `results/FACTS.md`, which the tools
generate from the run records.

## What is in here

| path | what it is |
|---|---|
| `challenges/*/Spec.antt` | The 24 specs. Each is under 40 lines and is the only thing a reader has to trust. |
| `degenerate/` | Six useless implementations that satisfy their law, and one negative control. |
| `calibration/` | Five files that check the checker: two must pass, three must be refused. |
| `tools/`, `./la` | Setup, calibration, spec sign-off, the measured runs, and the report. |
| `results/` | Every run, kept as it came out, and `FACTS.md`, generated from them. |
| `PLAN.md` | Hypotheses written before the runs, stage gates, stop rules. |
| `FINDINGS-REVIEW.md` | What prior write-ups say about AnTT, checked against its source. |
| `POST.md` | Rules for writing about the results. |
| `CLAUDE.md`, `KICKOFF.md` | Instructions for running the project with Claude Code. |

## Reproduce

Needs macOS or Linux, a few GB of disk, [rustup](https://rustup.rs), a C compiler, Python 3.11 or newer,
and [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) signed in. AnTT's README gives about 15 minutes and 9 GiB
of memory for its build.

```
./tools/setup.sh         # AnTT and proofloop at pinned commits, outside this folder
./la preflight           # the gate must refuse five cheats and accept what it should
./la typecheck           # the kernel reads each spec
./la lock write          # a person signs the specs off (only at a terminal)
./la run A B             # Claude proposes, the kernel judges
./la judge --degenerate  # the useless implementations, no model
./la run C               # the law-only contracts, named and anonymous
./la collect             # results/results.csv and results/FACTS.md
./la judge --reverify    # every accepted proof again, from scratch
```

## What this does not show

- One run per statement and model is a pilot, not a rate.
- These are textbook facts. Their proofs exist in other proof assistants, and nobody knows what a model saw
  in training.
- AnTT is an unmaintained research preview with known soundness holes. Its authors vouch for verdicts on
  x86-64 Linux only. On macOS it compiles but runs without its cache and without its proved kernel.
- The harness mounts AnTT's `std` and `native` libraries only, so the model had no access to AnTT's
  separate verified ring solver.
- Nothing here touches Rattle programs or machine code. It is AnTT statements and AnTT proofs.
- AnTT ships a machine translation of nearly all of Lean's Mathlib, which includes general matrix theory.
  The statements here are far smaller than what that translation already holds. What is here is a set of
  specs short enough to read, and a record of what happened when a model met them.

## Credits

- [AnTT and Rattle](https://github.com/anthropics/rattle) by Anthropic, Apache-2.0, at commit `3237c14`.
- [proofloop](https://github.com/vpetreski/proofloop) by Vanja Petreski, Apache-2.0, at commit `da5aed3`:
  the propose-check-feed-back loop, the gate and the receipt format are his. This project adds challenges
  and reads his records. His run-length example shows a weak spec accepting a useless encoder; Part C
  carries that idea to algebraic laws.
- Anthropic's own Rattle skill warns agents that a weak contract still verifies, and recommends sabotaging
  the implementation to see whether the build notices. Part C does that for algebraic laws.


