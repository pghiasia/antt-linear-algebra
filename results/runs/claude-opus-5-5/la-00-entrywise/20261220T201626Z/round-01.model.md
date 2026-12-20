```antt
from challenge.Spec use Claim, M2, MatEq

pub proof : Claim
proof A B h = λ i. record { a = h.0 i; b = h.1 i; c = h.2 i; d = h.3 i }
```

I haven't run this through the checker yet, so I don't know if the kernel accepts it.

In a cubical type theory, a path between two records can be built from a path for each field. The proof takes the four entry paths `h.0 … h.3` from `MatEq` and puts them together into one path in `M2`. It follows `val_path` in the standard library's `native/src/Fin.antt`, which proves equality the same way. At its two ends the path is `record { a = A.a; … }` and the same for `B`. The kernel must see these as equal to `A` and `B` (record eta). `Fin.val_path` relies on that too, so it should hold here.