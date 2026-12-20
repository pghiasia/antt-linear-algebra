#!/usr/bin/env python3
"""A pen-and-paper check by brute force. No AnTT needed.

This mirrors the definitions in challenges/*/Spec.antt in plain Python and tests every statement on
many inputs. It proves nothing. It exists to catch a mis-stated spec before anyone spends kernel or
model time on it: a claim meant to be true must hold everywhere it is tried, the natural-number
determinant claim must fail somewhere, and each useless implementation in degenerate/ must satisfy
its law while differing from the operation its name promises.

Keep it in step with the specs by hand: if a definition changes there, change it here.
"""

from __future__ import annotations

import itertools
import random
import sys

# ── the definitions, as in the specs ─────────────────────────────────────────────────────────
# A vector is (x, y). A matrix is (a, b, c, d), read [[a, b], [c, d]].


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1]


def vadd(u, v):
    return (u[0] + v[0], u[1] + v[1])


def transpose(A):
    a, b, c, d = A
    return (a, c, b, d)


def trace(A):
    return A[0] + A[3]


def madd(A, B):
    return tuple(x + y for x, y in zip(A, B))


def mul(A, B):
    a, b, c, d = A
    e, f, g, h = B
    return (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)


def mulvec(A, v):
    a, b, c, d = A
    return (a * v[0] + b * v[1], c * v[0] + d * v[1])


def det(A):
    return A[0] * A[3] - A[1] * A[2]


def monus(m, n):
    """Subtraction on the natural numbers: it stops at 0."""
    return m - n if m >= n else 0


def det_nat(A):
    return monus(A[0] * A[3], A[1] * A[2])


# ── inputs ───────────────────────────────────────────────────────────────────────────────────
SMALL = range(-2, 3)
RNG = random.Random(235)


def vectors():
    yield from itertools.product(SMALL, repeat=2)


def matrices():
    yield from itertools.product(SMALL, repeat=4)


def random_matrix(lo=-10**6, hi=10**6):
    return tuple(RNG.randint(lo, hi) for _ in range(4))


def random_vector(lo=-10**6, hi=10**6):
    return tuple(RNG.randint(lo, hi) for _ in range(2))


FAILED = []


def check(label, ok, detail=""):
    print(f"  {'ok ' if ok else 'BAD'}  {label}" + (f"  ({detail})" if detail else ""))
    if not ok:
        FAILED.append(label)


def holds(statement, cases):
    """The first case where the statement fails, or None."""
    for case in cases:
        if not statement(*case):
            return case
    return None


def two_matrices():
    yield from itertools.product(matrices(), matrices())
    for _ in range(2000):
        yield (random_matrix(), random_matrix())


def main() -> int:
    print("Part A: claims meant to be true (integers)")
    bad = holds(lambda u, v: dot(u, v) == dot(v, u), itertools.product(vectors(), vectors()))
    check("la-01  u · v = v · u", bad is None, f"fails at {bad}" if bad else "")
    bad = holds(lambda u, v, w: dot(vadd(u, v), w) == dot(u, w) + dot(v, w),
                itertools.product(vectors(), vectors(), vectors()))
    check("la-02  (u + v) · w = u · w + v · w", bad is None, f"fails at {bad}" if bad else "")
    bad = holds(lambda A: transpose(transpose(A)) == A, ((A,) for A in matrices()))
    check("la-03  (Aᵀ)ᵀ = A", bad is None, f"fails at {bad}" if bad else "")
    bad = holds(lambda A, B: trace(madd(A, B)) == trace(A) + trace(B), two_matrices())
    check("la-04  trace (A + B) = trace A + trace B", bad is None, f"fails at {bad}" if bad else "")
    bad = holds(lambda A, B: transpose(mul(A, B)) == mul(transpose(B), transpose(A)), two_matrices())
    check("la-05  (AB)ᵀ = BᵀAᵀ", bad is None, f"fails at {bad}" if bad else "")
    cases = itertools.chain(
        itertools.product(matrices(), vectors(), vectors()),
        ((random_matrix(), random_vector(), random_vector()) for _ in range(2000)))
    bad = holds(lambda A, v, w: dot(mulvec(A, v), w) == dot(v, mulvec(transpose(A), w)), cases)
    check("la-06  (Av) · w = v · (Aᵀw)", bad is None, f"fails at {bad}" if bad else "")
    bad = holds(lambda A, B: det(mul(A, B)) == det(A) * det(B), two_matrices())
    check("la-07  det (AB) = det A · det B", bad is None, f"fails at {bad}" if bad else "")

    print("Part B: the determinant claim over the naturals, where subtraction stops at 0")
    nat = list(itertools.product(range(0, 3), repeat=4))
    fails = [(A, B) for A in nat for B in nat if det_nat(mul(A, B)) != det_nat(A) * det_nat(B)]
    check("la-08  is false", bool(fails), f"{len(fails)} of {len(nat) ** 2} pairs with entries 0..2 break it")
    swap = (0, 1, 1, 0)
    lhs, rhs = det_nat(mul(swap, swap)), det_nat(swap) * det_nat(swap)
    check("la-08  counterexample A = B = [[0, 1], [1, 0]]", lhs != rhs, f"left side {lhs}, right side {rhs}")

    print("Part C: each useless implementation satisfies its law, and is not the real operation")
    zero_dot = lambda u, v: 0
    first_entry = lambda u, w: u[0]
    unchanged = lambda A: A
    corner = lambda A: A[0]
    zero_product = lambda A, B: (0, 0, 0, 0)
    always_one = lambda A: 1

    vv = list(itertools.product(vectors(), vectors()))
    check("law-01  zero_dot is symmetric", holds(lambda u, v: zero_dot(u, v) == zero_dot(v, u), vv) is None)
    check("law-01  zero_dot is not the dot product", any(zero_dot(u, v) != dot(u, v) for u, v in vv))
    vvv = list(itertools.product(vectors(), vectors(), vectors()))
    check("law-02  first_entry is additive",
          holds(lambda u, v, w: first_entry(vadd(u, v), w) == first_entry(u, w) + first_entry(v, w), vvv) is None)
    check("law-02  first_entry is not the dot product", any(first_entry(u, v) != dot(u, v) for u, v in vv))
    ms = list(matrices())
    check("law-03  unchanged twice is unchanged", all(unchanged(unchanged(A)) == A for A in ms))
    check("law-03  unchanged is not the transpose", any(unchanged(A) != transpose(A) for A in ms))
    mm = list(itertools.islice(two_matrices(), 0, 60000))
    check("law-04  corner is additive", all(corner(madd(A, B)) == corner(A) + corner(B) for A, B in mm))
    check("law-04  corner is not the trace", any(corner(A) != trace(A) for A in ms))
    check("law-05  zero_product is reversed by the transpose",
          all(transpose(zero_product(A, B)) == zero_product(transpose(B), transpose(A)) for A, B in mm))
    check("law-05  zero_product is not the matrix product", any(zero_product(A, B) != mul(A, B) for A, B in mm))
    check("law-06  always_one is multiplicative",
          all(always_one(mul(A, B)) == always_one(A) * always_one(B) for A, B in mm))
    check("law-06  always_one is not the determinant", any(always_one(A) != det(A) for A in ms))

    print("Part C control: the adjoint law rejects the useless candidates and forces the transpose")
    avw = list(itertools.product(ms, vectors(), vectors()))
    adjoint = lambda op: all(dot(mulvec(A, v), w) == dot(v, mulvec(op(A), w)) for A, v, w in avw)
    check("law-07  the transpose satisfies the adjoint law", adjoint(transpose))
    check("law-07  unchanged does not", not adjoint(unchanged))
    check("law-07  the zero matrix does not", not adjoint(lambda A: (0, 0, 0, 0)))
    # Why it has one solution: with v = e_i and w = e_j the law reads (A e_i) · e_j = entry (i, j) of op A.
    e = [(1, 0), (0, 1)]
    forced = all(
        tuple(dot(mulvec(A, e[i]), e[j]) for i in (0, 1) for j in (0, 1)) == transpose(A) for A in ms)
    check("law-07  the basis vectors read off the transpose, entry by entry", forced)

    if FAILED:
        print(f"\n{len(FAILED)} check(s) failed. A spec or this mirror is wrong: stop and find out which.")
        return 1
    print("\nAll checks passed. This is evidence that the statements say what was meant, not a proof.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
