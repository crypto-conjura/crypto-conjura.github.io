"""Check the run count at small lengths and the asymptotic example."""
from itertools import product
from math import comb, floor, fsum, lgamma, log, log1p, sqrt
from collections import Counter
from fractions import Fraction


def count_runs(word):
    return sum(b == 1 and a == 0 for a,b in zip(word, word[1:]))


def log_binom(n, k):
    return fsum(log(n-j) for j in range(k)) - lgamma(k+1)


for n in range(3,12):
    counts = {}
    for interior in product(range(2), repeat=n-2):
        word = (0,*interior,0)
        key = sum(word), count_runs(word)
        counts[key] = counts.get(key,0)+1
    for m in range(1,n-1):
        for k in range(1,min(m,n-m-1)+1):
            assert counts.get((m,k),0) == comb(m-1,k-1)*comb(n-m-1,k)
assert 83**2 < 48**2*3

# Check the Bernoulli projection and accumulator against the exact ring law.
p = Fraction(3, 17)
ring = ((0, 0), (1, 0), (0, 1), (1, 1))
probability = {symbol: p / 3 for symbol in ring}
probability[(0, 0)] = 1 - p
law = Counter()
for row in product(ring, repeat=4):
    total = 0
    emitted = []
    mass = Fraction(1)
    for symbol in reversed(row):
        total ^= symbol[0]
        emitted.append(total)
        mass *= probability[symbol]
    law[tuple(emitted)] += mass
for path, mass in law.items():
    flips = sum(left != right for left, right in zip((0, *path), path))
    assert mass == (2 * p / 3)**flips * (1 - 2 * p / 3)**(4 - flips)


def multiply_f2_matrices(left, right):
    entry = lambda row, col, matrix: (matrix >> (2 * row + col)) & 1
    return sum((sum(entry(i, t, left) * entry(t, j, right) for t in range(2)) % 2)
                << (2 * i + j) for i in range(2) for j in range(2))


def check_column_mixture(size, add, mul, coefficients):
    """Compare the original law with subgroup mixtures by exact enumeration."""
    theta = Fraction(1, 3)
    sparse_mass = [theta / size] * size
    sparse_mass[0] += 1 - theta
    actual = Counter()
    x, y = coefficients
    for u, v in product(range(size), repeat=2):
        actual[add(mul(x, u), mul(y, v))] += sparse_mass[u] * sparse_mass[v]
    expected = Counter()
    images = [{mul(c, u) for u in range(size)} for c in coefficients]
    for a, b in product(range(2), repeat=2):
        subgroup = {add(i, j) for i in images[0] if a or i == 0
                    for j in images[1] if b or j == 0}
        assert (a or b) == (len(subgroup) >= 2)
        for z in subgroup:
            expected[z] += theta**(a + b) * (1 - theta)**(2 - a - b) / len(subgroup)
    assert expected == actual
    flip = (1 - (1 - theta)**2) / 2
    assert actual[0] <= 1 - flip
    assert all(actual[z] <= flip for z in range(1, size))


for x, y in product(range(1, 4), repeat=2):
    check_column_mixture(4, lambda a, b: (a + b) % 4,
                         lambda a, b: (a * b) % 4, (x, y))
for x, y in [(1, 2), (2, 4), (3, 9), (9, 15), (15, 15)]:
    check_column_mixture(16, int.__xor__, multiply_f2_matrices, (x, y))
print("Exact column laws and transition bounds checked on Z/4Z and matrix rings.")

for n in (100_000, 1_000_000, 100_000_000, 10_000_000_000):
    m = n//4-1
    k = floor(24*sqrt(3)*log(n))
    a = 96*log(n)/n
    log_p = log_binom(m-1,k-1) + log_binom(n-m-1,k) + 2*k*log(a) + (n-2*k)*log1p(-a)
    assert log_p > log(0.02)-16*log(n)
    print(n, "failure-exponent upper estimate using one weight of one row", -log_p/log(n))
