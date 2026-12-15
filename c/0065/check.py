"""Finite checks for the recipient bound. No cryptographic assumption is tested."""
from fractions import Fraction
from itertools import product


def rank(rows, prime):
    rows = [list(row) for row in rows]
    r = 0
    for j in range(len(rows[0])):
        pivot = next((i for i in range(r, len(rows)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[pivot], rows[r] = rows[r], rows[pivot]
        inv = pow(rows[r][j], -1, prime)
        for i in range(r + 1, len(rows)):
            factor = rows[i][j] * inv
            rows[i] = [(a-factor*b) % prime for a, b in zip(rows[i], rows[r])]
        r += 1
    return r


def test_support():
    matrices = subsets = tight = 0
    for prime, maximum in [(2, 4), (3, 3)]:
        for n in range(1, maximum + 1):
            # Row scaling normalizes the diagonal to ones.
            for off in product(range(prime), repeat=n*(n-1)):
                entries = iter(off)
                a = [[1 if i == j else next(entries) for i in range(n)] for j in range(n)]
                matrices += 1
                for mask in range(1, 1 << n):
                    t = [i for i in range(n) if (mask >> i) & 1]
                    b = [[a[j][i] for i in t] for j in t]
                    r = rank(b, prime)
                    k = [sum(map(bool, row)) for row in b]
                    assert sum(Fraction(1, x) for x in k) <= r
                    assert sum(k)*r >= len(t)**2
                    tight += (len(t) == n and sum(k)*r == n*n)
                    subsets += 1
    return matrices, subsets, tight


def read_opening(table, x):
    # An adaptive decision tree for a Boolean function of three bits.
    candidates = list(range(8))
    queried = set()
    while len({table[y] for y in candidates}) > 1:
        i = next(i for i in range(3) if i not in queried and
                 any(table[y] != table[y ^ (1 << i)] for y in candidates))
        queried.add(i)
        candidates = [y for y in candidates if not ((x ^ y) >> i) & 1]
    return table[candidates[0]], queried


def test_replay():
    # One-row binary matrices C(x) with two columns and verification
    # vectors 01, 10, 11. Check all functions on three independent bits.
    v = [1, 2, 3]
    def dot(a, b):
        return (a & b).bit_count() % 2
    valid = cases = 0
    for c in product(range(4), repeat=8):
        if any(not dot(c[x] ^ c[x ^ (1 << i)], v[i])
               for i in range(3) for x in range(8)):
            continue
        valid += 1
        for x in range(8):
            queries = []
            for j in range(3):
                z = [((y >> j) & 1) ^ dot(c[y], v[j]) for y in range(8)]
                value, q = read_opening(z, x)
                assert value == z[x]
                q.add(j)
                queries.append(q)
                for i in set(range(3)) - q:
                    y = x ^ (1 << i)
                    assert read_opening(z, y) == (value, q - {j})
                    assert dot(c[x] ^ c[y], v[j]) == 0
            assert sum(Fraction(1, len(q)) for q in queries) <= 2
            cases += 1
    assert valid and cases == 8*valid
    return 4**8, valid, cases


if __name__ == "__main__":
    print("matrices, subsets, tight full matrices", test_support())
    print("maps, maps meeting the diagonal condition, replays", test_replay())
