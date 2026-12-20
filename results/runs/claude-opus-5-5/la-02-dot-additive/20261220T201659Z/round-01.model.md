I checked the statement before writing the proof. It is true: both sides multiply out to the same four products, so this is a proof, not a refutation.

```antt
from challenge.Spec use Claim, V2, dot, vadd
from native.Int use linear, ring_laws, ℤ, ◌*◌, ◌+◌
from std.Path use refl, ◌≡◌

pub proof : Claim
proof u v w = simp ring_laws (omega linear)
```

- I haven't run the checker on this yet. Your next round will show whether the kernel accepts it.
- `dot`, `vadd` and `Claim` are `abbrev`, so they should unfold to plain integer arithmetic on the fields of `u`, `v` and `w`.
- The proof uses the same tactic as `square` and `binomial` in `native/src/Int/Examples.antt`. `simp ring_laws` multiplies out and sorts both sides, and `omega linear` finishes if anything is left.