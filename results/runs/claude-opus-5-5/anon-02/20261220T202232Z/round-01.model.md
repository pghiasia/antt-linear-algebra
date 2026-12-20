```antt
from challenge.Spec use Contract, Two, g
from native.Int use ℤ, ◌+◌
from std.Path use refl, ◌≡◌

pub solution : Contract
solution = record
  { f = λ r t. r.x
  ; law = λ r s t. refl
  }
```

I haven't run the checker on this yet; the reasoning below is why I expect it to pass.
I set `f r t = r.x`, which is additive in its first argument, as the law requires.
`g` is an `abbrev`, so `(g r s).x` should reduce to `r.x + s.x` and the law holds by `refl`.