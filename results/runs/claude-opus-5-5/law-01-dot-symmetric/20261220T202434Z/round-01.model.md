```antt
from challenge.Spec use Contract, V2
from native.Int use mul_comm, ℤ, ◌*◌, ◌+◌
from std.Path use ap, ◌∙◌, ◌≡◌

pub dot : V2 → V2 → ℤ
dot u v = u.x * v.x + u.y * v.y

pub symmetric : (u v : V2) → dot u v ≡ dot v u
unfolding dot
symmetric u v =
  ap (λ a. a + u.y * v.y) (mul_comm u.x v.x)
    ∙ ap (λ b. v.x * u.x + b) (mul_comm u.y v.y)

pub solution : Contract
solution = record { dot = dot; symmetric = symmetric }
```

This hasn't been through the checker yet. I defined `dot u v` as `u.x * v.x + u.y * v.y`. The proof is two steps joined by `∙`. Each step uses `ap` to swap the factors in one product with `mul_comm` from `native.Int`; I found that lemma in `Int/Ring.antt`. I used `ap` because it changes exactly one product; `rw` might rewrite more than one. `unfolding dot` lets the goal reduce to the sum of products.