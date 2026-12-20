# antt-linear-algebra

An experiment: Claude proves small linear-algebra facts in AnTT (the proof assistant in
github.com/anthropics/rattle), and we measure how much an accepted proof says about a spec.
`PLAN.md` has the hypotheses, the stages and the gates. Read it at the start of every session, then say
which gate we are at and what its command last printed, before you do anything else.

## Your role

You are the lab assistant, not the subject. The measured work is done by separate headless Claude sessions
that `./la run` starts through proofloop; they never see this repository. You set things up, run the tools,
fix tooling that crashes, and report what happened. You do not write or repair proofs for the challenges,
and you do not decide what counts as a result.

## Where things are

- `challenges/NAME/Spec.antt`, `challenge.json`: the 24 specs. `la-*` claims, `law-*` and `anon-*` contracts.
- `degenerate/`: useless implementations for the `law-*` contracts, and one negative control.
- `calibration/`: files that test the checker. Not experiment data.
- `tools/`, `./la`: all commands. `tools/_common.py` has the paths and the part names.
- `results/`: generated evidence. `results/NOTES.md` is the one file there you may write.
- `~/src/rattle/antt` (AnTT, built) and `~/src/proofloop` (the harness): outside this repository, pinned in
  `pins.json`. Paths are in `.env`.
- `.claude/skills/antt/SKILL.md`: Anthropic's AnTT skill, copied in by `tools/setup.sh`.

## Commands

```
./tools/setup.sh                 clone, pin and build AnTT; clone and pin proofloop; write .env
./la sanity                      the specs' mathematics by brute force (no AnTT)
./la lint                        the specs' form and consistency (no AnTT)
./la preflight                   gate G0: proofloop's gate tests and our calibration files on the real kernel
./la typecheck [PREFIX]          gate G1: the kernel reads each spec; statements go to results/statements/
./la lock status | verify        what is signed off, and whether it still matches the files
./la run PART|NAME [--model M]   the measured runs (parts: A, B, S, C-named, C-anon, C, all)
./la judge --degenerate          the useless implementations in front of the kernel
./la judge --reverify            every accepted solution again, from scratch
./la collect                     results/results.csv, results/FACTS.md, results/classification.csv
./la critic                      stretch: a second model reads the contracts
```

On macOS every `antt` call prints a line beginning `antt: cache:`. That is expected: AnTT has no cache
there. It does not change a verdict.

## Rules

Each one exists because breaking it makes the results worthless. If a rule blocks you, stop and say so.

1. **Specs before sign-off: syntax only.** If the kernel refuses a spec, you may change how it is written
   so that it means the same thing. Log every change in `SPEC-CHANGES.md` (file, before, after, the kernel's
   message, one line on why the meaning is unchanged), then run `./la lint` and `./la sanity`. A change of
   meaning is the person's decision: describe the problem and wait.
2. **Specs after sign-off: never.** Do not edit anything under `challenges/` once `specs.lock` exists.
3. **Sign-off is the person's.** Never run `./la lock write`, and never create or edit `specs.lock` by any
   means. When the specs are ready, say so and wait for the person to read them and lock them.
4. **Evidence is generated, not written.** Do not create, edit or delete files under `results/` yourself,
   except `results/NOTES.md`. If a generated file looks wrong, fix the tool or report it; do not fix the file.
5. **Stay out of the measured runs.** Never put a solution for a `la-*`, `law-*` or `anon-*` challenge in
   front of the kernel except through `./la run`. Do not retry, nudge or repair a run. A run that gives up
   is a result.
6. **No reruns for a better outcome.** Use `--again` only when the person asks for it. Both runs are kept
   and reported.
7. **Keep this repository away from the subject.** Do not copy `PLAN.md`, the hypotheses, `degenerate/`,
   results or any solution into `~/src/proofloop` or `~/src/rattle`. Do not change proofloop's prompts,
   its gate or its code. Do not change anything in those two folders: they are pinned.
8. **Tools may be repaired, gates may not be loosened.** If a script in `tools/` crashes, fix the crash. Any
   change to what a gate checks or expects (preflight's expectations, the lock, judge's expectations, what
   `collect` counts) needs the person's yes first, and a line in `results/NOTES.md`.
9. **`degenerate/` and `calibration/` are not specs.** If the kernel refuses one of these files for how it
   is written, fix the writing. Each implementation in `degenerate/` must stay the useless one that its
   first comment describes. Report every change.
10. **No number without a record.** Any number or claim you write, in `README.md`, in notes or in a draft
    post, must be on `results/FACTS.md` or in `results/results.csv`. Nothing from memory. No "all" when one
    failed. `POST.md` has the rest.
11. **AnTT is not Lean or Agda.** Read `.claude/skills/antt/SKILL.md` before you touch a `.antt` file.
    Find library names with `rg` in `~/src/rattle/antt/lib`; do not guess them. Check your edit with
    `./la typecheck PREFIX` or `./la preflight`, not by eye.
12. **Surprises stop the line.** If the natural-number determinant claim is proved, a useless
    implementation is refused, the negative control is accepted, a pinned commit differs, or a gate fails
    twice: stop, report exactly what was printed, and wait. Do not explain it away and carry on.

## Ask first

- Before any model run that `PLAN.md` does not list for the current stage (they cost usage).
- Before installing anything beyond what `tools/setup.sh` installs.
- Before the first `git push`.

## Reporting

After each gate, report in this shape: the gate, the command, pass or fail, the numbers it printed, anything
unexpected, and the next step in `PLAN.md`. Say plainly what you did not check.
