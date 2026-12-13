"""Finite checks for AICR 0106. No test of LPN hardness or asymptotic security."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb


def dot(a, b):
    return (a & b).bit_count() % 2


def frames():
    # m = 5, d = 2. Enumerate both input columns and the extra vector.
    # Each 2-space has the same six ordered bases, hence counting spaces
    # suffices to compare the two conditional laws of ordered frames.
    V = range(1, 32)
    planes = {tuple(sorted((a, b, a ^ b))) for a, b in combinations(V, 2)}
    assert len(planes) == 155
    pooled = Counter()
    for u in V:
        actual = Counter()
        for a in V:
            for b in V:
                if len({0, u, a, b, u ^ a, u ^ b, a ^ b, u ^ a ^ b}) < 8:
                    continue
                perp = tuple(z for z in V if not (dot(u, z) or dot(a, z) or dot(b, z)))
                actual[perp] += 1
        target = {P for P in planes if all(dot(z, u) == 0 for z in P)}
        assert set(actual) == target and len(target) == 35
        assert set(actual.values()) == {24}
        pooled.update(actual)
    assert set(pooled) == planes and set(pooled.values()) == {168}


def parity():
    # Exhaust the distribution of one intersection, then use exact sign
    # multiplication over independent columns. Check the smallest dimension
    # separately by counting ordered pairs of intersections.
    m, w = 17, 2
    supports = [set(S) for S in combinations(range(m), w)]
    for S in supports:
        signs = [(-1) ** len(S & R) for R in supports]
        pair_mean = Q(sum(a * b for a in signs for b in signs), len(signs) ** 2)
        assert pair_mean ** 2 == Q(19, 34) ** 4
    for r in range(2, 6):
        for w in range(2, 31):
            m = 2 * w ** (r + 1) + 1
            counts = [comb(w, j) * comb(m - w, w - j) for j in range(w + 1)]
            assert sum(counts) == comb(m, w)
            beta = Q(sum(counts[::2]) - sum(counts[1::2]), sum(counts))
            assert beta >= 1 - Q(2 * w * w, m) >= 1 - Q(1, w ** (r - 1))
            if r == 2:
                assert beta ** (2 * w) >= Q(1, 16)
                assert (1 - Q(1, 2 * w * w)) ** (2 * w * w) >= Q(1, 4)


if __name__ == "__main__":
    frames()
    parity()
    print("Passed all 31 conditioned frame laws, the uniform law, and parity checks.")
