```antt
from challenge.Spec use Contract, M2, madd
from native.Int use linear, ℤ, ◌+◌
from std.Path use ◌≡◌

pub trace : M2 → ℤ
trace A = A.a + A.d

pub additive : (A B : M2) → trace (madd A B) ≡ trace A + trace B
unfolding trace
additive A B = omega linear

pub solution : Contract
solution = record { trace = trace; additive = additive }
```

I haven't run this through the checker yet, so the next round will show whether it passes.

- **`trace`:** the trace is the sum of the diagonal entries, `a + d`.
- **`additive`:** `madd` is an `abbrev`, so it unfolds by itself, and `unfolding trace` opens `trace`. The goal then becomes `(A.a + B.a) + (A.d + B.d) ≡ (A.a + A.d) + (B.a + B.d)`. That is linear, and `omega linear` from `native.Int` should prove it.