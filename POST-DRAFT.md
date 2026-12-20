# LinkedIn post, draft

Not ready to post. Every `[…]` is a slot that is filled from `results/FACTS.md` after gate G5, or deleted.
The lines without slots are true whatever the runs show. `POST.md` has the rules and the checklist.

---

[OPENING: use the first of these that FACTS.md supports, and delete the others.]
[a] A "determinant" that always returns 1 passed a formal proof check on my laptop this week.
[b] det(AB) = det(A)·det(B) is false. Over the natural numbers, anyway, and a proof checker made me see why.
[c] I gave Claude [N] linear algebra statements and a proof checker that takes nobody's word for anything.

On 17 December Anthropic published Rattle, a Rust-like research language in which a function's contract has to be proved before the code builds, and AnTT, the proof assistant those proofs are written in. The argument behind it: once models write most of the code, nobody can review all of it, so the code should arrive with a machine-checked proof and people should read the short contract instead. Both are an unmaintained research preview. I used AnTT only.

What I did, in one afternoon: 24 short specs about vectors and 2×2 matrices, drafted with Claude's help and each one read and signed off by me, with my predictions written down and locked before any run. Then Claude wrote the proofs, AnTT's kernel judged every attempt, and I read only the specs.

What happened:
• Claude proved [FACTS, Part A: k] of 8 statements. [det(AB) = det(A)·det(B) took [n] rounds, more than any other. / det(AB) = det(A)·det(B) was the one it did not finish in 12 rounds.]
• The same determinant statement over the natural numbers is false, because there 0 − 1 = 0. [FACTS, Part B: Claude refuted it with a counterexample in [n] round(s).]
• Six laws, six useless implementations: a determinant that is always 1, a transpose that does nothing. The kernel accepted [FACTS, Part C first half: k] of 6, each with a valid proof of the law.
• Given those same loose contracts, Claude built the real operation in [k] of 7 and a trivial one in [k] of 7. [With the names removed: [k] and [k].] [FACTS, Part C second half; needs your classification.]

What I learned: a proof kernel answers "does this proof fit this statement?" and it answers it for certain. It has nothing to say about "is this the statement I meant?" That part is still a person reading, and a 20-line spec is harder to read correctly than it looks. [One sentence of your own: what surprised you, or which prediction was wrong.]

Limits: one run per statement, textbook facts, and my Mac, where AnTT's authors do not vouch for its verdicts (they do on Linux). Nothing here is about Rattle programs or machine code.

The loop and the gate are Vanja Petreski's proofloop. My specs, every run and every failure are here: [repository link]

How would you review a spec you did not write?

---

## Where each slot comes from

| slot | section of `results/FACTS.md` | if the result is different |
|---|---|---|
| opening [a] | Part C, first half: the determinant implementation was accepted | use [b] or [c] |
| opening [b] | Part B: la-08 refuted | use [c] |
| proved k of 8, rounds for la-07 | Part A table, first runs | say what happened instead, including a prediction that failed |
| refuted in n rounds | Part B table | if it was not refuted, the sentence goes and you say what happened |
| k of 6 accepted | Part C, first half | report the real count and what was refused |
| real / trivial counts | Part C, second half, rows a person classified | drop the line if you did not classify |

Add "from my linear algebra course" after "24 short specs" only if these statements are in your course notes.
