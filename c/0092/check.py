"""Small exact checks for the four-message projection criterion. No hardness claim."""
from fractions import Fraction
from itertools import product
from math import prod


def degree(table, n):
    """Subset transform from truth table to algebraic normal form over F_2."""
    a = list(table)
    for i in range(n):
        for j in range(1 << n):
            if j & (1 << i):
                a[j] ^= a[j ^ (1 << i)]
    return max((j.bit_count() for j, bit in enumerate(a) if bit), default=-1)


def weight_checks():
    total = 0
    for n in range(5):
        for table in product(range(2), repeat=1 << n):
            total += 1
            d = degree(table, n)
            if any(table):
                assert sum(table) * (1 << d) >= 1 << n
        for d in range(n + 1):
            for y in range(1 << d):
                eq = [int(z % (1 << d) == y) for z in range(1 << n)]
                assert degree(eq, n) == d and sum(eq) * (1 << d) == 1 << n
    return total


def projections():
    # Two first messages b, two prefix bits z, one final bit w.
    count = 0
    for t in range(1 << 16):
        rows = [[int(any(t & (1 << (8*b + 2*z + w)) for w in (0, 1)))
                 for z in range(4)] for b in (0, 1)]
        bad = sum(any(row) for row in rows)
        for d in range(3):
            exceptions = sum(degree(row, 2) > d for row in rows)
            assert 4 * (bad - exceptions) <= (1 << d) * sum(map(sum, rows))
        count += 1
    # Existential projection can raise degree. Accept when w=0 and z1=1
    # or w=1 and z2=z3=1. Each fixed w gives degree <=2. The union has degree 3.
    a = [z & 1 for z in range(8)]
    b = [int((z & 6) == 6) for z in range(8)]
    assert [degree(c, 3) for c in (a, b, [i | j for i,j in zip(a,b)])] == [1,2,3]
    return count


def hash_checks():
    # Equality on d bits. The table contains m independent d-bit words.
    # Count every index map chosen independently of the words, including biased maps.
    count = cases = 0
    best = 1
    for d, m in product((1,2), (1,2,3,4)):
        N = 1 << d
        for index in product(range(m), repeat=N):
            win = 0
            for values in product(range(N), repeat=m):
                hits = sum(index[z] == j for j,z in enumerate(values))
                win += bool(hits)
                cases += 1
            miss = prod(N - index.count(j) for j in range(m))
            assert win == N**m - miss
            assert Fraction(miss, N**m) <= Fraction(m-1, m)**m
            best = min(best, Fraction(win, N**m))
            count += 1
        for mask in range(N):
            assert any(z == (z ^ mask) for z in range(N)) == (mask == 0)
    # The independence condition matters. Correlate the choice of index with the table.
    # For distinct entries one can always select an entry unequal to z.
    for t in product(range(4), repeat=2):
        assert any(z == t[int(z == t[0])] for z in range(4)) == (t[0] == t[1])
    return count, cases, best


if __name__ == "__main__":
    print("Boolean functions", weight_checks())
    print("continuation predicates", projections())
    print("index maps, map-table pairs, minimum success", hash_checks())
