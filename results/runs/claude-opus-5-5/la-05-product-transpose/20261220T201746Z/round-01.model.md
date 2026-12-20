```antt
from challenge.Spec use Claim
from native.Int use mul_comm
from std.Path use refl

pub proof : Claim
proof A B =
  ( rw (mul_comm A.a B.a, mul_comm A.b B.c) refl
  , rw (mul_comm A.c B.a, mul_comm A.d B.c) refl
  , rw (mul_comm A.a B.b, mul_comm A.b B.d) refl
  , rw (mul_comm A.c B.b, mul_comm A.d B.d) refl
  )
```

I haven't run the checker on this yet. The claim is true, so this is a proof, not a refutation.
Each of the four entries of (AB)ᵀ matches the same entry of BᵀAᵀ once the two factors in each product are swapped, so each one is closed with `rw` using two `mul_comm` facts.
`mul_comm : (a b : ℤ) → a * b ≡ b * a` is defined in `native.Int.Ring`, and `native.Int` re-exports it (`pub from Ring use *`).
The spec's definitions are all `abbrev`, so they unfold and the goals should show the entries directly.