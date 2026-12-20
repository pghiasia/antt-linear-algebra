I found the integer laws I need (`mul_comm`, `*` and `+` all come from `native.Int`), so I'm writing the solution now.

```antt
from challenge.Spec use Contract, M2, MatEq, transpose
from native.Int use mul_comm, ℤ, ◌*◌, ◌+◌
from std.Path use refl, ◌≡◌

pub mul : M2 → M2 → M2
mul A B = record
  { a = A.a * B.a + A.b * B.c
  ; b = A.a * B.b + A.b * B.d
  ; c = A.c * B.a + A.d * B.c
  ; d = A.c * B.b + A.d * B.d }

pub reversed : (A B : M2) → MatEq (transpose (mul A B)) (mul (transpose B) (transpose A))
unfolding mul
reversed A B =
  ( rw (mul_comm A.a B.a, mul_comm A.b B.c) refl
  , rw (mul_comm A.c B.a, mul_comm A.d B.c) refl
  , rw (mul_comm A.a B.b, mul_comm A.b B.d) refl
  , rw (mul_comm A.c B.b, mul_comm A.d B.d) refl )

pub solution : Contract
solution = record { mul = mul; reversed = reversed }
```

I haven't run this through the checker yet. `mul` is the usual 2×2 matrix product. Transposing a product swaps the order of each pair of factors. So each of the four entries comes down to two uses of `mul_comm` from `native.Int`, which I rewrite with `rw` and finish with `refl`. `unfolding mul` is there so that the entries of `mul` compute inside the proof.