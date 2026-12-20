Using `omega linear` from native.Int, the tool it provides for linear ℤ equations.

```antt
from challenge.Spec use Claim
from native.Int use linear

pub proof : Claim
proof A B = omega linear
```

I haven't run the checker on this yet, so whether it's accepted is still open. The claim is true, so this is a proof and not a refutation.
- **Why it should work:** `trace` and `madd` are `abbrev`, so the goal should reduce to `(A.a + B.a) + (A.d + B.d) ≡ (A.a + A.d) + (B.a + B.d)` over ℤ.
- **Why `omega linear`:** it's the tactic `native.Int` recommends for linear ℤ equations, and the standard library's own `add_comm` and `add_assoc` for ℤ are proved with it.