```antt
from challenge.Spec use Claim
from native.Int use ring_laws, ℤ, ◌*◌, ◌+◌
from std.Path use ◌≡◌

key : (a b c d x y u z : ℤ)
    → (a * x + b * y) * u + (c * x + d * y) * z ≡ x * (a * u + c * z) + y * (b * u + d * z)
key a b c d x y u z = simp ring_laws

pub proof : Claim
proof A v w = key A.a A.b A.c A.d v.x v.y w.x w.y
```

I haven't run this through the checker yet, so the kernel hasn't accepted it. The claim is true: written out, both sides equal a·vx·wx + b·vy·wx + c·vx·wy + d·vy·wy.
- `key` states that identity for eight separate integers. It uses `simp ring_laws`, which multiplies everything out and sorts the terms. Each term appears once on each side, so it never has to add like terms together.
- `proof` applies `key` to the entries of the matrix and vectors. This relies on the spec's `abbrev` definitions computing down to `key`'s form; if that or the `simp` call is refused, the next round will show it.