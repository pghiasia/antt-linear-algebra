# What the earlier research said, checked against the source

The plan for this project started from a research report on Rattle and AnTT written three days after the
release. Before building on it, each finding that the plan leans on was checked against the repositories
themselves: `anthropics/rattle` at commit `3237c14` (cloned and read) and `vpetreski/proofloop` at commit
`da5aed3` (source read in full). Checked on 2026-12-20.

| # | finding | checked against | verdict |
|---|---|---|---|
| 1 | Rattle is the language and AnTT is the proof assistant. Both are in one repository, a research preview that is not maintained. | `README.md`, `AGENTS.md` | **Confirmed.** |
| 2 | AnTT alone builds with rustup, a C compiler, about 9 GiB and about 15 minutes: `cargo build --release -p antt -p antt-core`. | `antt/README.md`, `antt/rust-toolchain.toml` (nightly-2026-08-15) | **Confirmed.** |
| 3 | It builds on macOS, according to people who tried. | `antt/docs/overview.md`; issue #6 | **Confirmed, and it matters more than the report said.** The docs state that on macOS AnTT compiles but is untested and has no cache, no watch on memory and no proved kernel. Verdicts are vouched for on x86-64 Linux only. Any write-up has to say so. |
| 4 | AnTT's arithmetic tactic is linear, so nonlinear identities will take more rounds or fail. | `antt/docs/primer-tactics.md`, `antt/lib/native/src/Int.antt`, `antt/lib/README.md` | **Too crude; the hypothesis was rewritten.** On native ℕ, `omega` multiplies products out and treats monomials as atoms. On ℤ the tools are `omega linear` and `simp ring_laws`; the library's header says the two together prove the formula for (x + y)² and not the one for (x + y)³. `ring` and `linarith` exist as verified solver functions in `lib/solver`, not as tactics, and the harness does not mount them. |
| 5 | Nobody has proved linear-algebra properties in AnTT. | the repository tree | **Misleading as worded.** AnTT's hand-written libraries (`std`, `native`, `solver`, `reals`) hold no matrices or determinants. But the repository ships a machine translation of nearly all of Mathlib, with files such as `LinearAlgebra/Matrix/Determinant/Basic`, `Trace` and `DotProduct`. General matrix theorems exist there already. Never write "first". |
| 6 | Nobody has measured spec weakness across a set of tasks. | proofloop's `tests/fixtures/weak-rle` | **Partly confirmed.** Single demonstrations exist (proofloop's weak run-length spec; a second author's vacuous spec, not re-checked here). Community tools aimed at contracts exist and were not examined. The safe claim is narrow: this was not found for linear algebra, or as named against anonymous contracts, as of the date searched. |
| 7 | proofloop: seven challenges, three models, all 21 runs ended accepted. | proofloop source and receipts | **Confirmed.** Also: it is Apache-2.0, it supports outside challenges, and it mounts `std` and `native` only. |
| 8 | Anthropic's skill tells the model never to weaken a contract and to break the body on purpose. | `skills/rattle/SKILL.md`, `skills/antt/SKILL.md` | **Confirmed for the Rattle skill only.** The AnTT skill, which is the one the measured sessions get, has no such rule. So nothing in their instructions says what to do with a loose contract. That is what Part C's second half looks at. |
| 9 | Vericoding benchmark figures (pass rates by language; the share of specs that were too weak). | not re-checked | **Unverified here.** Read the paper (arXiv:2509.22908) before citing a figure from it. |
| 10 | Star counts, forks, forum points. | n/a | **Leave out.** They change hourly and measure attention. |
| 11 | Speed claims for Rattle's compiler and demos. | `README.md` | **Not ours to repeat.** The README marks them as goals or preliminary. |

## What the check added

- `native.Int` gives ℤ as an ordered ring, with the rule sets `linear` and `ring_laws`. The specs use it.
- `tr` is a name in AnTT's prelude (transport). The specs call the trace `trace`.
- A statement can be stated entry by entry and still mean equality: records have η, and `la-00` asks for
  the bridge to `≡` as a proof.
- The plan's "drop a clause" way of weakening a spec was replaced by law-only contracts with a useless
  implementation for each, which is the test Anthropic's Rattle skill recommends.

## What could not be checked

AnTT was not built for this review, so none of the `.antt` files in this repository had met the kernel when
they were written. Gates G0 and G1 in `PLAN.md` are where they do.
