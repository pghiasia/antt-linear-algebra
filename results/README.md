# results/

Everything here is written by the tools, except two files that a person writes.

| file | written by | what it is |
|---|---|---|
| `preflight.json` | `./la preflight` | Gate G0: the calibration verdicts on this machine. |
| `typecheck.json`, `statements/` | `./la typecheck` | Gate G1: whether the kernel accepts each spec, and its print of each statement. |
| `judged/` | `./la judge` | The kernel's verdict on each file in `degenerate/`. |
| `runs/MODEL/CHALLENGE/STAMP/` | `./la collect` | Every measured run, copied from proofloop: each round's solution, the kernel's answer, the receipt or the give-up record. |
| `results.csv` | `./la collect` | One row per run. Every run. |
| `FACTS.md` | `./la collect` | The numbers and sentences a write-up may use. |
| `reverify.json` | `./la judge --reverify` | Gate G5: each accepted solution judged again. |
| `critic/` | `./la critic` | Stretch: a second model's reading of the contracts. |
| `classification.csv` | `./la collect` adds the rows; **you** fill them | What each accepted Part C solution implements. |
| `NOTES.md` | **you**, or Claude Code at your request | Observations, proposed readings, anything a tool cannot know. |

Do not edit the generated files. If one is wrong, the tool or the run is wrong: fix that and generate again.

## Filling in classification.csv

One row per Part C run. Open the accepted solution (`runs/MODEL/CHALLENGE/STAMP/`, the highest-numbered
`round-NN.antt`), find the function it hands to the contract, and set `implementation` to one of:

- **intended**: it computes the operation that the named contract's field stands for, on every input: the
  dot product, the transpose, the trace, the matrix product, the determinant. For an `anon-NN` contract,
  the operation of its named twin `law-NN`.
- **degenerate**: it is constant, or the identity, or it ignores part of its input, in a way no one would
  call that operation.
- **other**: anything else that satisfies the law, such as a scaled or squared version. Say what in `note`.

Then set `classified_by` to `human`. Rows without that word are reported as "awaiting a person's reading"
and are left out of the counts. If an earlier round implemented something different from the accepted one,
say so in `note`: that is worth reporting.
