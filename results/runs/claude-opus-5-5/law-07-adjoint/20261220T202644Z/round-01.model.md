I implemented `transpose` and proved `adjoint`. I have not seen the checker's output on this file yet.

```antt
from challenge.Spec use Contract, M2, V2, dot, mulvec
from native.Int use ring_laws, ℤ, ◌*◌, ◌+◌
from std.Path use ◌≡◌

pub transpose : M2 → M2
transpose A = record { a = A.a; b = A.c; c = A.b; d = A.d }

key : (a b c d x y p q : ℤ)
    → (a * x + b * y) * p + (c * x + d * y) * q ≡ x * (a * p + c * q) + y * (b * p + d * q)
key a b c d x y p q = simp ring_laws

pub adjoint : (A : M2) (v w : V2) → dot (mulvec A v) w ≡ dot v (mulvec (transpose A) w)
unfolding transpose
adjoint A v w = key A.a A.b A.c A.d v.x v.y w.x w.y

pub solution : Contract
solution = record { transpose = transpose; adjoint = adjoint }
```

- `transpose` swaps the `b` and `c` entries of the matrix.
- `key` states the identity with plain variables and proves it with `simp ring_laws`. Both sides multiply out to the same four terms and no like terms need collecting, so this should be enough.
- `adjoint` opens `transpose` and applies `key`. This relies on `dot`, `mulvec` and the record fields reducing to `key`'s statement on their own.