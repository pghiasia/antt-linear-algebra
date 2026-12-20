I'm making `f` ignore its inputs and always return the same value, every field `of_nat 0`. That makes each part of the law hold by `refl`.

```antt
from challenge.Spec use Contract, Four, Same, g
from native.Int use ℤ, of_nat
from std.Path use refl, ◌≡◌

abbrev zero4 : Four
zero4 = record { a = of_nat 0; b = of_nat 0; c = of_nat 0; d = of_nat 0 }

pub solution : Contract
solution = record
  { f = λ p q. zero4
  ; law = λ p q. (refl, refl, refl, refl)
  }
```

I haven't run the checker on this; the next round will show whether it's accepted.

- **The choice of `f`:** `f p q` is always `zero4`, a `Four` whose four fields are all `of_nat 0` (`of_nat` is exported by `native.Int`).
- **Why the law should hold:** both sides of the law become `g zero4` and `zero4`. They differ only in swapping fields `b` and `c`, and those fields are equal here.
- **Why `abbrev`:** `zero4` is an `abbrev` so its fields compute inside the law's type. Then each of the four parts should be accepted as `refl`.