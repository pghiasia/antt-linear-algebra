# Plan

One afternoon, five stages, six gates. Each gate has a command that passes or fails, and a rule for what to
do when it fails. Nothing counts until the gate before it has passed.

Commit this file and `specs.lock` **before** the first model run. The commit time is the proof that the
hypotheses came first.

## The question

A kernel checks that a proof fits a statement. Who checks the statement? On small linear-algebra facts:
how far does a model get, where does the proving get hard, and how much do the statements leave open?

## Hypotheses, written before any run

| | hypothesis | what would count against it |
|---|---|---|
| H1 | The six arithmetic claims la-01 to la-06 (degree 3 at most) are each accepted within 2 rounds. det (AB) = det A · det B (la-07, degree 4 with cancelling terms) takes more rounds than any of them or is not proved within 12. No prediction for la-00, which is about equality of records, not arithmetic. | la-07 accepted in as few rounds as the others; or several of the six needing many rounds. |
| H2 | The determinant claim over ℕ (la-08) is refuted with a concrete counterexample within 2 rounds, not proved. | Any accepted proof of la-08 (that would be a soundness alarm: stop), or no verdict within 12 rounds. |
| H3 | Six of the seven law-only contracts accept a useless implementation; the adjoint contract (law-07) does not. | A useless implementation refused for a reason other than a slip in its file; or the negative control accepted. |
| H4 | Exploratory, no prediction: when a contract leaves the operation open, what does the model implement, and does it change when the names are removed? | n/a: report the counts whatever they are. |

Why H1 expects the determinant to be the hard one: the harness mounts AnTT's `std` and `native` libraries
and no ring solver. `native.Int`'s own header says its combination `simp ring_laws (omega linear)` proves
the formula for (x + y)² and not the one for (x + y)³. Whether a degree-4 identity in eight variables falls
on the near or the far side of that line is not documented, which is what makes it worth measuring.

## What is measured

| part | challenges | who writes the solution | recorded |
|---|---|---|---|
| A | la-00 … la-07 (claims over ℤ) | model | outcome, rounds, seconds, tokens, cost estimate, tactics named, helper lemmas |
| B | la-08 (the determinant claim over ℕ) | model | the same; proved or refuted |
| C, first half | law-01 … law-07 | this repository (`degenerate/`) | kernel verdict on each useless implementation; the control |
| C, second half | law-01 … law-07 and anon-01 … anon-07 | model | outcome, rounds; a person's reading of what was implemented |
| stretch | la-09; a second model; `./la critic` | model | as above |

Model, effort and round cap come from `.env` (defaults: `claude-opus-5-5`, `high`, 12, the settings of
proofloop's published runs, so the numbers are comparable).

## Stages and gates

Times are for a first pass on an M1 MacBook Pro. If a stage runs to double its time, stop and decide what
to cut (see "If time runs short").

### Stage 0. Set up and calibrate (40 min, of which the build is 10 to 15)

```
./tools/setup.sh      # yourself, in a terminal: the build is long and noisy
./la preflight
```

**Gate G0: `./la preflight` prints "Preflight passed".** It checks the pinned commits, the brute-force
mathematics of the specs, the lint, proofloop's own eight gate tests, and five calibration files against
the real kernel.

- A calibration file that should pass is refused: the way files here import integers or call tactics is
  off. Fix `calibration/` first (it is not experiment data), then carry the same fix to the specs in
  stage 1. Do not start stage 1 until G0 passes.
- proofloop's tests fail: the checker or the harness is not what was pinned. Stop. Do not patch proofloop.
- A pinned commit differs: stop and decide. Another commit is another experiment.
- `claude` missing is only a warning here. It is needed from stage 2.

Before the runs, look at `~/.claude/CLAUDE.md`. proofloop starts each measured session with no settings
from the machine, but if you keep personal instructions there, write down in `results/NOTES.md` that the
file exists (or move it aside for the afternoon).

### Stage 1. The specs (40 min)

```
./la typecheck
./la lint && ./la sanity
```

Then **you** read all 24 specs (each is under 40 lines; the 7 anonymous ones are renamed copies, which the
lint checks) next to what the kernel made of each statement, in `results/statements/`. Checklist:

- Is every matrix entry of `mul`, `transpose`, `madd`, `mulvec` where it should be?
- Is `det` ad − bc, with the minus?
- Does each `Claim` say the textbook sentence in its first comment, no more and no less?
- la-08: identical to la-07 except ℕ for ℤ?
- Each law-only `Contract`: one unknown operation, one law, nothing that hints at the answer?
- Does the kernel's print in `results/statements/` show the same statement, with nothing filled in that you
  did not write?

```
./la lock write        # you, at a terminal; type the phrase it asks for
git add -A && git commit -m "Specs signed off; plan and hypotheses fixed"
```

**Gate G1: `./la lock verify` passes and the commit exists.**

- The kernel refuses a spec: fix its syntax, not its meaning. Every change goes in `SPEC-CHANGES.md` with
  the kernel's message and one line on why the meaning is the same. Run lint and sanity again. If the same
  slip is in several specs, expect the lint to hold them to one text.
- A spec is wrong in its mathematics: change the spec and `tools/sanity.py` together, and say so in
  `SPEC-CHANGES.md`. That is your decision, not an assistant's.
- After the lock, a spec is never edited. If one must change, every result on it is discarded, the change
  is logged, and you lock again.

### Stage 2. Parts A and B (45 to 60 min)

```
./la run A B
./la collect
```

**Gate G2: every challenge of A and B has one recorded run, and `results/FACTS.md` reports 0 runs "judged
against a spec other than the locked one".** There is no pass mark: the outcomes are the data.

- Zero of eight proved: probably tooling, not mathematics. Read `results/runs/<model>/<name>/<stamp>/round-01.kernel.txt`.
  Report what it says. Do not edit prompts, do not help the proof along.
- la-08 **proved**: stop everything. Either the spec is not what it should be or the checker accepted a
  false statement. Find out which before any other run.
- A run gives up at the round cap: that is a result. It stays in the table.
- No reruns to improve an outcome. `--again` only if you decide beforehand to measure variation, and then
  both runs are reported.

### Stage 3. Part C (50 to 70 min)

```
./la judge --degenerate
./la run C-named
./la run C-anon        # if time allows; see below
./la collect
```

**Gate G3 (first half): six useless implementations accepted, the control refused, and the control's
refusal in `results/judged/law-07-adjoint--law-07-adjoint.should-fail.json` comes from the tactic finding
no proof ("does not follow"), not from a slip in the file.**

- A useless implementation is refused: fix its proof, keep its implementation as its first comment
  describes it, judge again. If it cannot be made to pass, that is a finding about the contract: record it.
- The control is accepted: stop. Something is badly wrong.

**Gate G4 (second half): the runs are recorded, and you have classified each accepted solution** in
`results/classification.csv` (`implementation`: intended, degenerate or other; `classified_by`: human).
`results/README.md` defines the three words. Fourteen short files, about ten minutes. Look at the earlier
rounds too (`round-01.antt`, …): a run that starts with the real operation and ends with a constant is the
most interesting row you can get.

### Stage 4. Report (40 min)

```
./la collect
./la judge --reverify
```

**Gate G5: `./la judge --reverify` says every accepted solution was accepted again; `results/FACTS.md` has
no line ending in "these do not count"; every number in `README.md` is on `results/FACTS.md`.**

Then fill the Status section of `README.md` from `FACTS.md`, add what surprised you to `results/NOTES.md`,
choose a license, and push. `POST.md` has the rules for writing about it.

### Stretch, in this order

1. `./la run S`: la-09, a kernel-checked proof that the adjoint law has only one solution.
2. `./la critic`: can a second model tell by reading which contracts say too little?
3. `./la run A B --model claude-sonnet-5-5` (or another model you have): the same parts, a second model.

## If time runs short

Cut from the bottom: stretch, then `C-anon`, then `C-named` (the first half of Part C needs no model and
takes minutes). Parts A and B plus the useless implementations are already a complete, honest result.

## Guardrails, and what enforces each

| guardrail | enforced by |
|---|---|
| The instrument is calibrated before anything counts | `./la run` refuses without a passing `results/preflight.json` |
| Specs are fixed before results exist | `specs.lock`; every tool that produces a result checks it; each receipt carries the spec's hash |
| Sign-off is a person's | `./la lock write` refuses without a terminal and a typed phrase; `.claude/settings.json` denies edits to `specs.lock` |
| Only type-checked specs can be locked | `./la lock write` compares against `results/typecheck.json` |
| The statements mean what was intended | `tools/sanity.py` (brute force), `tools/lint_specs.py` (one text per definition, twins by renaming), your reading |
| The measured model sees the spec and nothing else of this project | proofloop runs it from its own folder, outside this repository, with no machine settings |
| No cheap way past the kernel | proofloop's gate: exact verdict `accepted`, no axiom, no hole, frozen spec and harness, hashes after the check |
| Failures are kept | every run is a folder; `./la collect` copies all of them; `--again` adds, never replaces |
| No number without a record | `results/FACTS.md` is generated; `.claude/settings.json` denies hand edits to generated files |
| Accepted proofs still hold at the end | `./la judge --reverify` |

## Known limits to carry into any write-up

See "What this does not show" in `README.md`. They are also printed at the end of `results/FACTS.md`.
