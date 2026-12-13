"""Exact small checks for c/0103. These do not certify the asymptotic proof."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod


def parity(x, s):
    return (x & s).bit_count() % 2


def collision_check():
    # Inputs of four bits. Ignore the last bit to obtain lists of size two.
    X = range(16)
    seeds = range(8)
    lists = {x: {y for y in X if sum(parity(x, s) == parity(y, s)
                                    for s in seeds) > 4} for x in X}
    assert all(len(a) == 2 for a in lists.values())
    # Two blocks always have the same most significant bit.
    W = [(x, y) for x, y in product(X, repeat=2) if x//8 == y//8]
    assert len(W) == 128
    for j in range(3):
        for J in combinations(range(2), j):
            hits = Counter(tuple(w[i] for i in J) for w in W)
            assert max(hits.values()) * 8**j <= len(W)
            for w in W:
                count = sum(all(v[i] in lists[w[i]] for i in J) for v in W)
                assert Q(count, len(W)) <= Q(2, 8)**j
    pairs = 0
    for a, b in product(seeds, repeat=2):
        hist = Counter((parity(x, a), parity(y, b)) for x, y in W)
        pairs += sum(n*n for n in hist.values())
    direct = Q(pairs, 64*len(W)**2)
    expanded = sum(prod(1 + (v[i] in lists[w[i]]) for i in range(2))
                   for w in W for v in W)
    assert direct == Q(expanded, 4*len(W)**2)
    assert direct <= (Q(1, 2) + Q(2, 8))**2


def density_check():
    # Every nonempty subset of {0,1,2,3}^2, with uniform mass.
    points = list(product(range(4), repeat=2))
    projections = [(), (0,), (1,), (0, 1)]
    for mask in range(1, 1 << len(points)):
        support = [w for i, w in enumerate(points) if mask >> i & 1]
        remainder = support
        while 4*len(remainder) >= len(support):
            for J in reversed(projections):
                counts = Counter(tuple(w[i] for i in J) for w in remainder)
                x, cnt = max(counts.items(), key=lambda it: it[1])
                if cnt*2**len(J) >= len(remainder):
                    break
            piece = [w for w in remainder if tuple(w[i] for i in J) == x]
            assert len(piece) == cnt
            assert 4*cnt*2**len(J) >= len(support)
            for B in projections:
                if set(B).isdisjoint(J):
                    h = Counter(tuple(w[i] for i in B) for w in piece)
                    assert max(h.values())*2**len(B) <= len(piece)
            remainder = [w for w in remainder if w not in piece]


if __name__ == "__main__":
    collision_check()
    density_check()
    print("Collision agreement and density checks passed on 65,535 nonempty supports.")
