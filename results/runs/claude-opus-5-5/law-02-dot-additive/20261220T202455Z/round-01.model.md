I defined `dot` as the usual dot product. The proof of `additive` is a chain of `ℤ` lemmas I looked up in `native.Int.Ring`, which `native.Int` re-exports. I haven't run the checker on this, so the kernel's verdict next round is the real test.

```antt
from challenge.Spec use Contract, V2, vadd
from native.Int use ℤ, ◌+◌, ◌*◌, add-mul, add_assoc, add_left_comm
from std.Path use ap, sym, ◌∙◌, ◌≡◌

dotp : V2 → V2 → ℤ
dotp u w = u.x * w.x + u.y * w.y

shuffle : (a b c d : ℤ) → a + b + (c + d) ≡ a + c + (b + d)
shuffle a b c d =
    add_assoc a b (c + d) ∙ ap (a +◌) (add_left_comm b c d) ∙ sym (add_assoc a c (b + d))

additivep : (u v w : V2) → dotp (vadd u v) w ≡ dotp u w + dotp v w
unfolding dotp
additivep u v w =
    (λ i. add-mul u.x v.x w.x i + add-mul u.y v.y w.y i)
    ∙ shuffle (u.x * w.x) (v.x * w.x) (u.y * w.y) (v.y * w.y)

pub solution : Contract
solution = record { dot = dotp; additive = additivep }
```

- `dotp u w = u.x * w.x + u.y * w.y`.
- `additivep` uses `add-mul` to multiply out both components, which gives `(a + b) + (c + d)`.
- `shuffle` rearranges that into `(a + c) + (b + d)`, which is the right-hand side.
- The proof depends on `vadd` (an `abbrev`) and the record fields computing once `dotp` is unfolded.