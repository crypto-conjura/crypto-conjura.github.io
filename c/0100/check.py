"""Exact checks for the parity compression note. Run with python3."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb, prod


def endpoint_check():
    # Integer counts for the parity set after s toggles, tracking
    # multiplicity per particular endpoint of cardinality r.
    checks = 0
    for D in (2, 4, 8, 16, 32, 64, 128):
        row = [1] + [0] * (D + 1)
        maxima = {}
        for s in range(1, D // 2 + 1):
            row = [r * row[r - 1] + (D - r) * row[r + 1]
                   for r in range(D + 1)] + [0]
            assert sum(comb(D, r) * row[r] for r in range(D + 1)) == D ** s
            if s % 2:
                j = (s + 1) // 2
                maxima[s] = F(max(row), D ** s)
                assert max(row) == row[1]
                assert maxima[s] <= F(prod(range(1, s + 1, 2)), D ** j)
        for q in range(1, D // 2 + 1):
            for k in (2, 3, 6, 11):
                load = sum(comb(q, s) * maxima[s] ** k for s in range(1, q + 1, 2))
                assert F(q, D ** k) <= load <= F(8 * q, 5 * D ** k)
                checks += 1
    return checks


def weighted_check():
    # Compare the exact weighted maximum for each odd s with Section 6.
    checks = 0
    for D in (8, 16, 32, 64, 128, 256):
        row = [1] + [0] * (D + 1)
        endpoints = {}
        for s in range(1, D // 8 + 1):
            row = [r * row[r - 1] + (D - r) * row[r + 1]
                   for r in range(D + 1)] + [0]
            if s % 2:
                endpoints[s] = tuple(row)
        for q in range(1, D // 8 + 1):
            for x in range(1, D // (8*q) + 1, 2):
                masses = {s: F(max(v[h] * x**h for h in range(1, s + 1, 2)), D**s)
                          for s, v in endpoints.items() if s <= q}
                for k in (2, 3, 7):
                    upper = sum(comb(q, s) * v**k for s, v in masses.items())
                    assert upper <= F(64, 55) * q * F(x, D)**k
                    checks += 1
    for r in range(1, 65):
        for j in range(r + 1):
            assert comb(2*r, 2*j) <= comb(r, j) * (2*r - 1)**j
    return checks


def all_binary_channels():
    # Exhaust every binary-valued deterministic channel on the sufficient
    # data for D=2, k=2, q=1. Each input symbol is (y1, y2, parity).
    channels = list(product((0, 1), repeat=8))
    for channel in channels:
        deltas = []
        for a, b, c, d in product((-1, 1), repeat=4):
            g = (a * c, a * d, b * c, b * d)
            delta = sum(g[i] * (channel[2*i] - channel[2*i+1]) for i in range(4))
            deltas.append(F(delta, 4) ** 2)
        assert sum(deltas) / len(deltas) <= F(1, 4)
    return len(channels)


def repeated_rows():
    # Tiny example allowing a nonempty odd triple. Compute the character
    # load by enumeration and by the one-column return formula independently.
    D, k, q = 8, 2, 3
    counts = Counter()
    for s in (1, 3):
        for pairs in product(range(D ** k), repeat=s):
            key = 0
            for pair in pairs:
                i, j = divmod(pair, D)
                key ^= (1 << i) | (1 << (D + j))
            counts[key] += comb(q, s) * (D ** k) ** (q - s)
    assert F(max(counts.values()), D ** (k * q)) == (
        F(q, D ** k) + F(3 * D - 2, D ** 3) ** k)


def encoder_check():
    for s in range(1, 75):
        absolute = F(sum(comb(s, i) * abs(s - 2*i) for i in range(s + 1)), 2 ** s)
        assert 3 * absolute ** 2 >= s
    cases = 0
    for D in (2, 4, 8, 16, 32):
        for k in (2, 3, 5):
            N = D ** k
            for q in range(1, D // 2 + 1):
                for M in (2, 3, 5, 16, N // q, N, 3 * N):
                    m = min(M // 2, N // q)
                    s = N // (q * m)
                    assert 1 <= s and 2 * m <= M
                    assert N <= 2 * q * m * s <= 2 * N
                    assert F(2, s) >= min(1, F(q * (M - 1), N))
                    cases += 1
    return cases


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    repeated_rows()
    print(weighted_check(), "weighted loads and moment coefficients passed")
    print(endpoint_check(), "loads,", all_binary_channels(), "binary channels,",
          encoder_check(), "bin choices and repeated-row count passed")
