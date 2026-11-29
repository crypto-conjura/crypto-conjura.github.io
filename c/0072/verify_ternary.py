"""Check the three-prover soundness inequalities on small finite groups."""

from fractions import Fraction
from itertools import product


def queries(p, dimension):
    group = list(product(range(p), repeat=dimension))
    index = {point: i for i, point in enumerate(group)}
    triples = [(i, j, index[tuple((a + b) % p for a, b in zip(x, y, strict=True))])
               for i, x in enumerate(group) for j, y in enumerate(group)]
    return group, triples


def check(p, dimension):
    group, samples = queries(p, dimension)
    size = len(group)
    functions = tuple(product(range(p), repeat=size))
    affine = {(slope, offset): tuple((sum(a*b for a, b in zip(slope, x, strict=True)) + offset) % p
                                    for x in group)
              for slope in group for offset in range(p)}
    distance = {(f, key): Fraction(sum(x != y for x, y in zip(f, g, strict=True)), size)
                for f in functions for key, g in affine.items()}
    kappas = (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(2, 3), Fraction(59, 81))
    threshold = Fraction(2, 9)
    for f, g, h in product(functions, repeat=3):
        rejected = sum((f[x] + g[y] - h[z]) % p != 0 for x, y, z in samples)
        d = Fraction(rejected, len(samples))
        s = None
        if d < threshold:
            for slope, a, b in product(group, range(p), range(p)):
                keys = ((slope, a), (slope, b), (slope, (a+b) % p))
                ds = [distance[fn, key] for fn, key in zip((f, g, h), keys, strict=True)]
                if max(ds) <= d:
                    s = sum(ds)
                    assert d >= s - 2 * (ds[0]*ds[1] + ds[0]*ds[2] + ds[1]*ds[2])
                    assert d >= s - Fraction(2, 3)*s*s >= Fraction(9, 11)*s
                    break
            assert s is not None
        for k in kappas:
            beta = 2 / (11 - 9*k)
            proof_check = min(1, k+s) if s is not None else 1
            assert beta*proof_check + (1-beta)*(1-d) <= Fraction(7, 9) + threshold*beta
    return len(functions)**3


if __name__ == "__main__":
    total = check(2, 2) + check(3, 1)
    assert Fraction(7, 9) + Fraction(2, 9)*Fraction(2, 5) == Fraction(13, 15)
    assert Fraction(13, 15)**5 < Fraction(1, 2)
    assert 3**15 < 2**24
    print(f"Checked {total:,} triples of functions at five affine soundness thresholds.")
    print("Five ternary blocks have soundness below 1/2 and fit in 24 bits.")
