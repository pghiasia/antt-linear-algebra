```antt
from challenge.Spec use Contract, Four, Two, g, h
from native.Int use linear, ring_laws, ℤ, ◌*◌, ◌+◌
from std.Path use ◌≡◌

pub tr : Four → Four
tr p = record { a = p.a; b = p.c; c = p.b; d = p.d }

pub tr-law : (p : Four) (s t : Two) → g (h p s) t ≡ g s (h (tr p) t)
unfolding tr
tr-law p s t = simp ring_laws (omega linear)

pub solution : Contract
solution = record { f = tr; law = tr-law }
```

I haven't run the checker on this file yet, so I don't know if the kernel accepts it.

- **`f`:** it's the transpose (swap `b` and `c`). Expanding both sides, the law needs `f p` to have `a`, `c`, `b`, `d` in that order.
- **`law`:** once `g`, `h` and `tr` are unfolded, both sides have the same four products. So `simp ring_laws` should multiply out and sort them to match, and `omega linear` handles anything left.