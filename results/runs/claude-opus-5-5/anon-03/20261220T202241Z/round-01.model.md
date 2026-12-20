```antt
from challenge.Spec use Contract
from std.Path use refl

pub solution : Contract
solution = record { f = λ p. p; law = λ p. (refl, refl, refl, refl) }
```
I haven't run the checker on this yet, so I don't know if the kernel accepts it.

This makes `f` the identity function. Then `f (f p)` reduces to `p` by computation alone, so each of the four parts of `Same` should be proved by `refl`.

`f` is written as a λ inside the record rather than as a separate named definition. A named definition would stay shut (closed to computation) unless I added an `unfolding` line.