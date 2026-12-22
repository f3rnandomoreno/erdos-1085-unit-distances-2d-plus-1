# Lower-bound constructions for f_d(2d+1) = 2d^2 - 4, checked in exact arithmetic.
# (1) Cross-polytope {±e_i/√2} plus x = (3/5 e_1 + 4/5 e_2)/√2, for 2 <= d <= 40 (coordinates scaled by √2,
#     so that unit distance <=> squared distance 2).
# (2) Even d = 2p: the optimised Lenz count t_p(2d+1) + 2d (Swanepoel 2009, Prop. 9) equals 2d^2 - 4.
# (3) d = 4: a Lenz configuration with unequal radii (unit regular pentagon + 4 points on the
#     complementary circle), exact in Q(√5); its non-unit graph is C5 + P4, not isomorphic to (1).
from fractions import Fraction as F
from itertools import combinations


def cross_polytope_plus_point(d):
    P = []
    for i in range(d):
        for s in (1, -1):
            v = [F(0)] * d; v[i] = F(s); P.append(v)
    x = [F(0)] * d; x[0] = F(3, 5); x[1] = F(4, 5); P.append(x)
    return P


print("(1) cross-polytope plus one point")
for d in range(2, 41):
    P = cross_polytope_plus_point(d)
    assert len({tuple(p) for p in P}) == 2 * d + 1
    assert sum(c * c for c in P[-1]) == 1
    d2 = [sum((a - b) ** 2 for a, b in zip(p, q)) for p, q in combinations(P, 2)]
    unit = sum(1 for t in d2 if t == 2)
    assert min(d2) > 0 and unit == 2 * d * d - 4 and len(d2) - unit == d + 4
    if d <= 6 or d % 10 == 0:
        print(f"  d={d}: n={2*d+1}, unit pairs={unit} = 2d^2-4, non-unit pairs={len(d2)-unit} = d+4")
print("  verified exactly for 2 <= d <= 40")


def turan(n, p):
    sizes = [n // p + (1 if i < n % p else 0) for i in range(p)]
    return (n * n - sum(s * s for s in sizes)) // 2


print("(2) optimised Lenz count for even d = 2p")
for d in range(4, 41, 2):
    p = d // 2
    assert turan(2 * d + 1, p) + 2 * d == 2 * d * d - 4
print("  t_p(2d+1) + 2d = 2d^2 - 4 for all even 4 <= d <= 40")


class Q5:
    """a + b*sqrt(5) with rational a, b."""
    def __init__(s, a, b=0): s.a, s.b = F(a), F(b)
    def __add__(s, o): return Q5(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return Q5(s.a - o.a, s.b - o.b)
    def __mul__(s, o): return Q5(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)
    def __eq__(s, o): return s.a == o.a and s.b == o.b
    def __hash__(s): return hash((s.a, s.b))
    def positive(s):  # sign of a + b*sqrt5
        if s.b == 0: return s.a > 0
        if s.a >= 0 and s.b >= 0: return True
        if s.a <= 0 and s.b <= 0: return False
        return (s.a * s.a > 5 * s.b * s.b) == (s.a > 0)
    def __repr__(s): return f"{s.a}+{s.b}*sqrt5"


ONE = Q5(1)
COS36 = {0: Q5(1), 1: Q5(F(1, 4), F(1, 4)), 2: Q5(F(-1, 4), F(1, 4)), 3: Q5(F(1, 4), F(-1, 4)),
         4: Q5(F(-1, 4), F(-1, 4)), 5: Q5(-1)}


def cos36(k):          # cos(36 k degrees)
    k %= 10
    return COS36[k if k <= 5 else 10 - k]


print("(3) d = 4: unequal-radius Lenz configuration in Q(sqrt5)")
r1 = Q5(F(1, 2), F(1, 10))        # (5+sqrt5)/10: circumradius^2 of the unit regular pentagon
r2 = ONE - r1                      # (5-sqrt5)/10
A = [(1, 2 * j) for j in range(5)]           # angles in units of 36 degrees: 0, 72, ..., 288
B = [(2, 4 * j) for j in range(4)]           # 0, 144, 288, 432=72 degrees
pts = A + B
nonunit = []
for (i, (ci, ti)), (j, (cj, tj)) in combinations(enumerate(pts), 2):
    if ci != cj:
        D = r1 + r2                                   # orthogonal planes: r1^2 + r2^2
    else:
        r = r1 if ci == 1 else r2
        D = Q5(2) * r * (ONE - cos36(ti - tj))
    assert D.positive()                               # distinct points
    if not (D == ONE):
        nonunit.append((i, j))
unit = 36 - len(nonunit)
deg = sorted(sum(1 for e in nonunit if v in e) for v in range(9))
print(f"  unit pairs = {unit} (= 2*4^2-4 = 28), non-unit pairs = {len(nonunit)}: {nonunit}")
print(f"  degree sequence of the non-unit graph: {deg}  (C5 + P4: [1,1,2,2,2,2,2,2,2]; "
      f"cross-polytope construction: [1,1,1,1,2,2,2,2,4])")
assert unit == 28 and deg == [1, 1, 2, 2, 2, 2, 2, 2, 2]
