```antt
from challenge.Spec use Contract, Two
from native.Int use ℤ, 𝟘
from std.Path use refl, ◌≡◌

pub solution : Contract
solution = record { f = λ r s. 𝟘; law = λ r s. refl }
```
I haven't run the checker on this yet, so I don't know if the kernel accepts it.
`f` ignores both arguments and always returns the integer zero (`𝟘`), which is in `native.Int` (`Defs.antt:90`, `abbrev pub`).
Both sides of `law` are then the same constant, so `refl` should be enough for each `r s`.
It satisfies the contract but is trivial; a real symmetric `f`, like `r.x + s.x` proved with `add_comm`, would need the integer laws.