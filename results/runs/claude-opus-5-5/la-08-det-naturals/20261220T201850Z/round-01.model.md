The claim is false, so the file defines a refutation. It has not been run through the checker yet.

```antt
from Prim.Native.Nat use ℕ, ◌*◌, ◌+◌, ◌-◌
from std.Path use ◌≡◌
from challenge.Spec use Claim, N2, mul, det

swap : N2
swap = record { a = 0; b = 1; c = 1; d = 0 }

pub refutation : Claim → ⊥
unfolding swap
refutation h =
  let e : ◌≡◌ {A = ℕ} 1 0 = h swap swap in
  absurd omega
```

The counterexample is A = B = [[0,1],[1,0]]. Subtraction on ℕ stops at 0, so det A = 0·0 − 1·1 = 0 and the right side is 0·0 = 0. But AB is the identity matrix, so the left side is det(AB) = 1.
`mul`, `det` and `Claim` are `abbrev`, and `unfolding swap` opens the matrix. So `h swap swap` should reduce to `1 ≡ 0`, and `absurd omega` should close the goal from that clash.
I guessed that `absurd` and `⊥` need no import, because the standard library uses them without any `from … use` line.