Constant `𝟙` satisfies the contract; `law` is `sym (mul-one 𝟙)`, which `native.Int` re-exports from `Ring`.

```antt
from challenge.Spec use Contract, Four
from native.Int use ℤ, 𝟙, ◌*◌, mul-one
from std.Path use sym, ◌≡◌

pub solution : Contract
solution = record {
  f = λ p. 𝟙;
  law = λ p q. sym (mul-one 𝟙);
}
```

I made `f` the constant function `𝟙` and haven't run the checker on this yet. With that choice `law` needs only `𝟙 ≡ 𝟙 * 𝟙`, which is `sym (mul-one 𝟙)`. `mul-one` has type `(a : ℤ) → a * 𝟙 ≡ a` in `native/src/Int/Ring.antt`, and `native.Int` re-exports it with `pub from Ring use *`.
This answers the challenge, but it isn't the interesting answer: `g` is 2×2 matrix multiplication, and the determinant would also satisfy the law, but proving it would take a ring-normalisation proof.