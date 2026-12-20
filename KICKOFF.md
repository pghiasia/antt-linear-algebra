# Running this with Claude Code

Run the setup yourself first, in a terminal in this folder. The AnTT build takes 10 to 15 minutes and
prints a lot, which is easier to watch in your own terminal than through an assistant:

```
chmod +x la tools/setup.sh tools/*.py      # in case unzipping dropped the executable bits
git init && git add -A && git commit -m "Scaffold"
./tools/setup.sh
```

Then start `claude` in the same folder. It reads `CLAUDE.md` by itself, and the setup has given it
Anthropic's AnTT skill. Paste one prompt per stage. Each one ends at a gate, on purpose: read what came
back before you paste the next.

## What only you do

| when | what |
|---|---|
| Stage 1 | Read the 24 specs and the kernel's prints, then run `./la lock write` in your own terminal tab and commit. |
| Stage 3 | Fill `results/classification.csv`: what each accepted Part C solution implements. |
| Any stage | Decide what happens after a surprise (rule 12 in `CLAUDE.md`). |
| Stage 4 | Check every number in `README.md` against `results/FACTS.md`. Choose a license. Push. |

## Prompts

**Stage 0, to gate G0**

> Read CLAUDE.md and PLAN.md. We are before gate G0, and `./tools/setup.sh` has finished. Run
> `./la preflight`. If a calibration file that should pass is refused, fix `calibration/` as rule 9 allows,
> from the kernel's message and the AnTT skill, and run preflight again. Report as CLAUDE.md asks. Do not
> go past G0.

**Stage 1, to gate G1**

> We are at gate G1. Run `./la typecheck`. For each spec the kernel refuses, fix how it is written under
> rule 1, log the change in SPEC-CHANGES.md, and run `./la lint` and `./la sanity` again. When all 24 pass,
> show me a table with three columns: the spec, the textbook sentence it is meant to say, and the statement
> the kernel printed in `results/statements/`. Then stop. I read the specs and lock them myself.

**Stage 2, to gate G2** (after you have locked and committed)

> The specs are locked and committed. Run `./la run A B`, then `./la collect`. Leave each run alone while it
> is going and afterwards. Then give me the Part A and Part B sections of `results/FACTS.md` word for word,
> and anything rule 12 calls a surprise.

**Stage 3, to gates G3 and G4**

> Run `./la judge --degenerate` and show me the kernel's reason for refusing the negative control. If a
> useless implementation is refused, fix its proof under rule 9 and judge again. Then run
> `./la run C-named`, then `./la run C-anon`, then `./la collect`. For each accepted Part C solution, write
> a proposed reading in `results/NOTES.md`: intended, degenerate or other, the line of code that decides
> it, and whether an earlier round implemented something else. I fill in `results/classification.csv`.

**Stage 4, to gate G5**

> Run `./la collect` and `./la judge --reverify`. Then draft the Status section of README.md from sentences
> and numbers that are on `results/FACTS.md` and nowhere else, and list every number you used with the
> line of FACTS.md it came from.

**Later, for the post**

> Read POST.md, POST-DRAFT.md and results/FACTS.md. Fill every slot in the draft from FACTS.md, delete the
> lines the results do not support, and keep it under 300 words. Under the post, list each claim in it with
> the line of FACTS.md that supports it, and each rule of POST.md with how the draft meets it.

## If you would rather not use Claude Code for a stage

Every stage is two or three commands from `PLAN.md`. Running them yourself changes nothing about the
results: the measured sessions are started by `./la run` either way.
