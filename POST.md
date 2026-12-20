# Rules for writing about this

For a README section, a LinkedIn post, or anything else that leaves this repository. A draft with slots to
fill is in `POST-DRAFT.md`. Nothing is posted before gate G5 in `PLAN.md` has passed.

## The rules

1. **Every number comes from `results/FACTS.md`.** Copy it; do not retype it from memory, and do not round
   it into a nicer one. "5 of 8", never "most" and never "63%": with eight statements a percentage reads
   as a rate, and one run each is not a rate.
2. **The names are right.** Rattle is the language. AnTT is the proof assistant. This project used AnTT
   only. proofloop is Vanja Petreski's harness, not yours: say so and link it.
3. **The scope is in the post, in plain words:** how many statements, which model, one run each, textbook
   facts about 2×2 matrices.
4. **The limits are in the post, in one or two sentences:** AnTT is an unmaintained research preview; its
   authors vouch for verdicts on x86-64 Linux only and this ran on a Mac; nothing here is about Rattle
   programs or machine code.
5. **Failures are in the post.** A statement that was not proved, a run that gave up, a prediction that
   was wrong: these are the parts a careful reader trusts you for. If a hypothesis in `PLAN.md` failed,
   say which.
6. **The link works and shows the evidence:** the repository, with `results/` and `specs.lock` committed.

## Do not write

- "first", "nobody has". AnTT ships a translation of nearly all of Mathlib, matrices included, and the
  field moves daily. If you must, write "I did not find" and the date you looked.
- "formally verified", "bug-free", "provably correct" about anything here. The kernel is unaudited and a
  proof only ties a proof to a statement.
- "Claude can prove linear algebra" or "Claude cannot". One run of a few textbook facts supports neither.
- That the determinant result shows a limit of AnTT. The harness did not mount AnTT's ring solver.
- Anything about machine code, x86, or Rattle's speed. None of it was touched.
- Anthropic's own benchmark claims as facts. Its README marks them as goals or preliminary.
- "Rust is dead", or any ranking of languages.
- That your course covered a statement, unless it is in your course notes.

## Shape that works

150 to 300 words. Open with one concrete result, not with the announcement. One or two sentences on what
was released. What you did, in numbers. What happened, as three or four short lines. What you learned, in
your own words. The limits. Credit and link. One question for the reader.

## Before you post

- [ ] `./la collect` and `./la judge --reverify` were run today, and FACTS.md has no line ending in "these
      do not count".
- [ ] Every number in the post is on FACTS.md. Read them side by side.
- [ ] You searched again for work like this ("AnTT linear algebra", "AnTT determinant", the awesome-rattle
      lists). If someone has done it since, link them.
- [ ] Every rule above holds. Ask one person who was not involved to read it for overclaiming.
- [ ] The repository is public, the link opens, and a license is chosen.
