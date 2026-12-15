"""Exact tests for the public-helper note. Run python3 -IB check.py.

The first solver keeps every possible hidden tuple and counts the
optimal vector prediction separately for every future probe vector.
The second works directly with posterior sizes. Both allow stopping.
These tests exercise the finite prediction problem, not the oracle coupling.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product


def exhaustive(n, r):
    vectors = tuple(product(range(n), repeat=r))

    @lru_cache(None)
    def best(worlds, q):
        good = 0
        for probes in vectors:
            counts = Counter(tuple(x == y for x, y in zip(w, probes))
                             for w in worlds)
            good += max(counts.values())
        if q:
            for i in range(r):
                for a in range(n):
                    yes = tuple(w for w in worlds if w[i] == a)
                    no = tuple(w for w in worlds if w[i] != a)
                    if yes and no:
                        good = max(good, best(yes, q-1) + best(no, q-1))
        return good

    return lambda q: 1 - F(best(vectors, q), len(vectors)**2)


@lru_cache(None)
def risk(n, sizes, q):
    unresolved = sum(m > 1 for m in sizes)
    ans = 1 - F(n-1, n)**unresolved
    if not q or not unresolved:
        return ans
    for m in set(sizes) - {1}:
        rest = list(sizes)
        rest.remove(m)
        hit = risk(n, tuple(sorted(rest + [1])), q-1)
        miss = risk(n, tuple(sorted(rest + [m-1])), q-1)
        ans = min(ans, (hit + (m-1)*miss)/m)
    return ans


@lru_cache(None)
def finish(candidates, target, q):
    """Completion probability for the first target sorted lists."""
    if target == 0:
        return F(1)
    if q == 0:
        return F(0)
    m = candidates[0]
    return sum(F(2 if t == m-1 else 1, m)
               * finish(candidates[1:], target-1, q-t)
               for t in range(1, min(q, m-1)+1))


@lru_cache(None)
def adaptive_tail(sizes, target, q):
    if not target:
        return F(1)
    if not q:
        return F(0)
    options = []
    for m in set(sizes):
        rest = list(sizes)
        rest.remove(m)
        first = adaptive_tail(tuple(rest), target-1, q-1)
        if m == 2:
            options.append(first)
        else:
            miss = adaptive_tail(tuple(sorted(rest + [m-1])), target, q-1)
            options.append((first + (m-1)*miss)/m)
    return max(options)


def average_test(n, r):
    """Minimize error plus price per query over all fresh decisions."""
    no_service = 1 - F(n-1, n)**r
    full_cost = r*F((n-1)*(n+2), 2*n)
    price = no_service/full_cost

    @lru_cache(None)
    def priced(sizes):
        ans = 1 - F(n-1, n)**len(sizes)
        for m in set(sizes):
            rest = list(sizes)
            rest.remove(m)
            first = priced(tuple(rest))
            miss = first if m == 2 else priced(tuple(sorted(rest + [m-1])))
            ans = min(ans, price + (first + (m-1)*miss)/m)
        return ans

    assert priced((n,)*r) == price*full_cost == no_service


def main():
    full = 0
    for n, r in ((2, 1), (3, 1), (4, 1), (5, 1), (2, 2),
                 (3, 2), (4, 2), (2, 3), (3, 3)):
        compare = exhaustive(n, r)
        for q in range(r*(n-1)+1):
            assert compare(q) == risk(n, (n,)*r, q)
            full += 1

    tails = 0
    for r in range(1, 5):
        for sizes in combinations_with_replacement(range(2, 8), r):
            for target in range(1, r+1):
                for q in range(sum(sizes) - r + 1):
                    assert adaptive_tail(sizes, target, q) == finish(sizes, target, q)
                    tails += 1

    checked = 0
    for n in range(2, 11):
        for r in range(1, 5):
            average_test(n, r)
            for q in range(r*(n-1)+1):
                f = risk(n, (n,)*r, q)
                a = F(n-1, n)
                gain = sum((a**(r-j) - a**(r-j+1))*finish((n,)*r, j, q)
                           for j in range(1, r+1))
                assert f == 1 - a**r - gain
                assert (r-F(2*q, n))/(n+r) <= f
                if r == 1:
                    assert f == (F(n-q, n*n) if q < n-1 else 0)
                if q >= r*r and 4*q <= r*n <= 8*q:
                    assert f >= F(r*r, 18*q)
                checked += 1
    for t in range(1, 65):
        assert sum(F(1, 2**s) for s in range(1, t+1))/t == (1-F(1, 2**t))/t
    # For a truncated geometric law on blocks of width ell the last
    # block collects all remaining mass. Test both threshold policies.
    cutoffs = 0
    for ell, blocks in ((2, 3), (4, 5), (8, 6)):
        weights = [F(1, ell*2**min(k//ell+1, blocks-1))
                   for k in range(ell*blocks)]
        assert sum(weights) == 1
        for r in (1, 2, 7):
            for q in (r*r, 3*r*r, 7*r*r, 64*r*r):
                for avg in (False, True):
                    cutoff = F(q*ell, 2*r) if avg else F(q, r)
                    use = tail = F(0)
                    for k, mass in enumerate(weights, 1):
                        n = 2**k
                        if n <= cutoff:
                            use += mass*r*n
                            if not avg:
                                assert r*n <= q
                        else:
                            tail += mass*min(1, F(2*r, n))
                    assert use <= q and tail <= 4*r/(ell*cutoff)
                    cutoffs += 1
    print(f"{full} exhaustive comparisons, {checked} adaptive cases, "
          f"{tails} completion tails, 36 average-price tests, 64 stopping checks, {cutoffs} budget checks")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    main()
