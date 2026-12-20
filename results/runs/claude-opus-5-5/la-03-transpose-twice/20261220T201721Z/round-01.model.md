```antt
from challenge.Spec use Claim
from std.Path use refl

pub proof : Claim
proof A = (refl, refl, refl, refl)
```

The claim is true, so this is a proof and not a refutation. It has not been run through the checker yet.
- `transpose`, `MatEq` and `Claim` are all `abbrev`, so they unfold without an `unfolding` line.
- Transposing twice gives back the same four entries in the same places: a, b, c, d.
- So each of the four entry equations should hold by `refl`, which I imported from `std.Path`.