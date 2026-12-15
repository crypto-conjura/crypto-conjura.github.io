"""Exact finite checks for the restriction-moment note. Run with python3."""

from fractions import Fraction
from itertools import product
from math import comb, prod


def row_pairs():
    # All pairs of 3 x 2 sign tables, including classes of unequal weights.
    tables = list(product(product((-1, 1), repeat=2), repeat=3))
    count = 0
    for f in tables:
        terms = [sum(a * b for a, b in zip(u, v)) for u in f for v in f]
        for g in tables:
            total = sum(a * b for u, v in zip(f, g) for a, b in zip(u, v))
            for d in (1, 2, 3):
                w = Fraction(sum(t ** (2 * d) for t in terms), 9 * 2 ** (2 * d))
                assert Fraction(total, 6) ** (4 * d) <= len(set(g)) * w
                count += 1
    return count


def pairings():
    # Count even column multiplicities directly. Compare to the moment
    # computed by summing over all possible Hamming distances of two rows.
    for width in (2, 3, 4, 5):
        for d in (1, 2, 3, 4):
            even = sum(all(cols.count(i) % 2 == 0 for i in set(cols))
                       for cols in product(range(width), repeat=2 * d))
            expected = sum(comb(width, i) * (width - 2 * i) ** (2 * d)
                           for i in range(width + 1))
            assert even * 2 ** width == expected
            assert even <= prod(range(1, 2 * d, 2)) * width ** d
            assert even <= (2 * d * width) ** d


def compression():
    # One marked leaf passes through three binary gates, each with a
    # frozen side input. Every such chain still gives at most four rows.
    gates = list(product((0, 1), repeat=4))
    for chain in product(gates, repeat=3):
        rows = set()
        for outside in product((0, 1), repeat=3):
            row = (0, 1)
            for gate, bit in zip(chain, outside):
                row = tuple(gate[2 * x + bit] for x in row)
            rows.add(row)
        assert len(rows) <= 4


def balanced_completion():
    # Three single-bit blocks. Use a basis in each block, so the eight
    # coefficients of the multilinear form are the eight values of Q.
    # Check all shifts, all forms and all transversals of the four pairs.
    for shift in range(1, 8):
        pivot = shift & -shift
        pairs = [(i, i ^ shift) for i in range(8) if not i & pivot]
        tables = []
        for mask in range(256):
            f = tuple(((mask >> i) ^ (mask >> (i ^ shift)) ^
                       int(bool(i & pivot))) & 1 for i in range(8))
            assert sum(f) == 4
            assert all(f[i] ^ f[j] == 1 for i, j in pairs)
            tables.append(f)
        for points in product(*pairs):
            patterns = [tuple(f[i] for i in points) for f in tables]
            assert len(set(patterns)) == 16
            assert all(patterns.count(p) == 16 for p in set(patterns))


def parameters():
    # Integer log K, with the error term binding in some but not all cases.
    for a in (1, 2, 5):
        for h in (9, 12, 18, 25):
            k = 2 ** h
            r = (16 * a + 1) * h
            for L in (10 * k, 32 * a * h * k):
                d = min(k // 4, L // (32 * a * h))
                assert 1 <= 4 * d <= k
                assert 32 * a * d * h <= min(L, 2 ** k - r)
                assert 8 + r * d <= 32 * a * d * h
            # Section 7 at the largest q. Scale the errors by 2^q.
            assert 2 ** k >= k * h + 2 * h + 4
            assert Fraction(2, 2 ** k) + Fraction(3, 16) <= 1


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print(row_pairs(), "table comparisons passed")
    pairings()
    compression()
    balanced_completion()
    parameters()
    print("Pairings, unary chains, translated tables and exponents passed")
