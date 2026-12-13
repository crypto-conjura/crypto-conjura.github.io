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


def fractional_list_check():
    # The four odd-weight linear forms on three bits. Check the exact
    # extractor error at k=2 on all flat sources, then the pointwise
    # recurrence for every binary test on the seed-output pair.
    seeds = (1, 2, 4, 7)
    domain = range(8)
    delta = max(sum(abs(sum(parity(x, s) for x in flat) - 2)
                    for s in seeds) for flat in combinations(domain, 4))
    eta = Q(delta, 16)
    assert 0 < eta < Q(1, 2)
    exceptional = 0
    for mask in range(256):
        f = [[(mask >> (2*i+y)) & 1 for y in (0, 1)] for i in range(4)]
        h = Q(sum(map(sum, f)), 8)
        q = Q(sum(map(max, f)), 4)
        real = [Q(sum(f[i][parity(x, s)] for i, s in enumerate(seeds)), 4)
                for x in domain]
        bad = [value > h+eta for value in real]
        assert sum(bad) < 4
        exceptional += sum(bad)
        for value, flag in zip(real, bad):
            assert value <= h+min(eta, q)+q*flag
    assert exceptional


def overlap_check():
    # All 255 uniform nonempty supports on three bits, two seeds per
    # coordinate. Preserve every possible length of the real prefix.
    bits2 = list(product(range(2), repeat=2))
    bits = list(product(range(2), repeat=3))
    # Use one uniform seed bit: zero forces output zero and one copies x.
    # Prefix probabilities are stored as integer counts.
    for mask in range(1, 256):
        support = [x for i, x in enumerate(bits) if mask >> i & 1]
        p = Counter({(): len(support)})
        refs = [p.copy()]
        for j in range(1, 4):
            real = Counter(tuple((s[i], s[i]*x[i]) for i in range(j))
                           for x in support for s in product(range(2), repeat=j))
            # Scale real counts by 2^j, so real and reference mass grow by 4.
            real = Counter({u: n*2**j for u, n in real.items()})
            excess = sum(max(0, sum(abs(real[z+(v,)]-p[z])
                                     for v in bits2) - 2*p[z])
                         for z in p)
            for i, ref in enumerate(refs):
                prev = sum((p & ref).values())
                ref = Counter({z+(v,): count for z, count in ref.items()
                               for v in bits2})
                assert 2*sum((real & ref).values()) >= 6*prev-excess
                refs[i] = ref
            refs.append(real.copy())
            p = real


def rare_seed_check():
    for size in (2, 4, 8):
        for bad in range(1, size+1):
            # Probability that no replaced output is a one at a bad seed.
            for s in range(1, 4):
                good = sum(all(v >= 2*bad or v % 2 == 0 for v in sample)
                           for sample in product(range(2*size), repeat=s))
                assert Q(good, (2*size)**s) == (1-Q(bad, 2*size))**s


if __name__ == "__main__":
    collision_check()
    density_check()
    fractional_list_check()
    overlap_check()
    rare_seed_check()
    print("Collision, density, list, prefix overlap and rare-seed checks passed.")
