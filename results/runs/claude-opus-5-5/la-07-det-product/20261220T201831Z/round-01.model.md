```antt
from challenge.Spec use Claim
from native.Int use linear, ring_laws

pub proof : Claim
proof A B = simp ring_laws (omega linear)
```

I haven't run this through the checker yet. The claim is true: det(AB) = det A · det B is the standard identity for 2×2 matrices.
- **How the proof works:** `mul` and `det` are `abbrev`, so the goal unfolds into a polynomial identity in the eight entries. `simp ring_laws` multiplies both sides out and sorts them, but it does not combine like terms.
- **The open question:** the expanded sides cancel, for example A.a·B.a·A.c·B.b against A.a·B.b·A.c·B.a. I hand that step to `omega linear`, treating the sorted degree-4 products as unknowns. This follows the library's `square` and `binomial` examples. If the checker refuses it, my next try is the ring solver in `lib/solver`.