```antt
from challenge.Spec use Contract, Four, g
from native.Int use ℤ, ◌+◌
from std.Path use refl, ◌≡◌

pub solution : Contract
solution = record
  { f = λ p. p.a
  ; law = λ p q. refl
  }
```

I haven't run the checker on this yet, so whether the kernel accepts it is still open.
- I chose `f` to return the `a` field. Then `f (g p q)` is `(g p q).a`, which should reduce to `p.a + q.a` because `g` is an `abbrev`, so `law` should hold by `refl`.
- I wrote `f` as a lambda inside the record rather than as a separate definition, because a separate one would stay closed and `refl` would not go through.