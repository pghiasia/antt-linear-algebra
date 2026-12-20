```antt
from challenge.Spec use Contract, M2, MatEq
from std.Path use refl, ◌≡◌

pub tr : M2 → M2
tr A = record { a = A.a; b = A.c; c = A.b; d = A.d }

pub tr-tr : (A : M2) → MatEq (tr (tr A)) A
unfolding tr
tr-tr A = (refl, refl, refl, refl)

pub solution : Contract
solution = record { transpose = tr; involutive = tr-tr }
```

I haven't run this through the checker yet, so the next round will show whether the kernel accepts it.

- **Definition:** `tr` swaps the entries `b` and `c` and leaves `a` and `d` alone.
- **Proof:** `tr-tr` opens `tr` with `unfolding tr`. Transposing twice then reduces each entry back to the original, so each of the four parts of `MatEq` should check as `refl`.
- **Packaging:** `solution` puts the two into a `Contract` record.