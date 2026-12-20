```antt
from challenge.Spec use Contract, Four, Two, g, h
from native.Int use linear, ring_laws, ℤ, ◌*◌, ◌+◌
from std.Path use ◌≡◌

core : (a b c d sx sy tx ty : ℤ) →
  (a * sx + b * sy) * tx + (c * sx + d * sy) * ty ≡ sx * (a * tx + c * ty) + sy * (b * tx + d * ty)
core a b c d sx sy tx ty = simp ring_laws (omega linear)

pub tr : Four → Four
tr p = record { a = p.a; b = p.c; c = p.b; d = p.d }

pub tr-law : (p : Four) (s t : Two) → g (h p s) t ≡ g s (h (tr p) t)
unfolding tr
tr-law p s t = core p.a p.b p.c p.d s.x s.y t.x t.y

pub solution : Contract
solution = record { f = tr; law = tr-law }
```

This version has not been checked yet. Last round, `simp ring_laws` left `(tr p).a` and the other fields unreduced, so `omega` could not match the terms on the two sides. Now the algebra goes in a separate lemma, `core`, about eight plain integers, with no records in it. `tr-law` just calls `core` on the fields. Under `unfolding tr` its type should then match the goal, since `g` and `h` are abbrevs and the fields of a record written out in full reduce.