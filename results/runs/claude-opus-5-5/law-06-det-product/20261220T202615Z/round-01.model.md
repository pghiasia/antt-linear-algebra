I can't run the checker myself, so this is a guess based on what's in `native.Int`. I've written the real determinant, `a·d − b·c`, and copied the proof method the library uses for `(x + y)² `.

```antt
from challenge.Spec use Contract, M2, mul
from native.Int use linear, ring_laws, ℤ, ◌*◌, ◌+◌, ◌-◌
from std.Path use ◌≡◌

det2 : M2 → ℤ
det2 m = m.a * m.d - m.b * m.c

det2-mul : (A B : M2) → det2 (mul A B) ≡ det2 A * det2 B
unfolding det2
det2-mul A B = simp ring_laws (omega linear)

pub solution : Contract
solution = record {
  det = det2;
  multiplicative = det2-mul;
}
```

- `det2` is the usual determinant, and the proof is in `det2-mul`. `mul` is an `abbrev`, so the matrix product opens on its own.
- `simp ring_laws` multiplies both sides out and sorts the terms. Then `omega linear` treats each product as one unknown and cancels the matching terms.
- If `simp` hits a limit or leaves a goal, I'll break the proof into smaller rewriting steps.