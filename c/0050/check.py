"""Finite checks for the sequential history note. Python 3.10+, no packages.

Verify Ghoshal's two-event condition on small abstract directed graphs and
the integer budgets at boundary values. This does not test a hash function.
"""

from itertools import product
from math import isqrt


def check(ok):
    if not ok:
        raise ArithmeticError("failed check")


def prior(edges):
    seen, kept, dropped = set(), [], []
    for u, v in edges:
        seen.add(u)
        (dropped if v in seen else kept).append((u, v))
        seen.add(v)
    return kept, dropped


def reach(start, edges, length):
    seen = {start}
    for _ in range(length):
        seen |= {v for u, v in edges if u in seen}
    return seen


def possible(edges, cut, root, length):
    kept, dropped = prior(edges[:cut])
    z = [root] + [v for _, v in edges[cut:]]
    for i, u in enumerate(z):
        r = reach(u, kept, length)
        if any(x in r for x, _ in dropped):
            return True
        if any(j != i and v in r for j, v in enumerate(z)):
            return True
    return False


def multiple_walks(edges, root, length):
    # Count walks with edge identities, allowing repetitions and unequal lengths.
    paths = [root]
    endpoints = set()
    for _ in range(length):
        paths = [v for a in paths for u, v in edges if u == a]
        if endpoints.intersection(paths) or len(paths) != len(set(paths)):
            return True
        endpoints.update(paths)
    return False


def graph_checks():
    vertices = range(3)
    count = 0
    for edges in product(tuple(product(vertices, repeat=2)), repeat=4):
        for root in vertices:
            for length in (2, 3):
                if multiple_walks(edges, root, length):
                    for cut in range(5):
                        check(possible(edges, cut, root, length))
                        count += 1
    return count


def budget(n, b, q):
    # sqrt(n) may be nonintegral. Use only integer calculations.
    check(q*q >= 512**2*n and q*q <= b*b*n and q*b <= n)
    d = b//8
    k = isqrt(q*q//(256**2*n))
    heads = 2*d*(q//(8*d))
    end = isqrt(16*n-1)+1
    check(16*d >= b and k >= 2 and 256*k <= b)
    check(512**2*k*k*n >= q*q)
    check(q <= 8*heads and 4*heads <= q)
    check(32*d*heads <= n)
    check(16*heads-64*k*k*d >= q)
    check((q//4)*q >= 128*k*k*64*n)
    check(end*(end-1) >= 12*n)
    check(heads+q//4+end*k <= q)
    check(2*d+k+1 <= b-1)


def scales():
    count = 0
    for t in range(10, 42):
        m = 2**t
        n, b, s, time = m**10, m**2, m**3, m**4
        check(s*time*b*m == n and time**2*m**2 == n)
        check(b*s*s*time**3 == n*n)
        for q in (512*isqrt(n), 512*isqrt(n)+1, s*time-1, s*time):
            budget(n, b, q)
            count += 1
        for bits in (4*t-1, 4*t, 4*t+1):
            block_time = 2**bits
            for phase in range(1, 3*t+1):
                length = 2**(phase-1)
                q = length*(block_time//2)
                check(q*12 >= (4*length-1)*block_time)
        # Also exercise floors with non-square state space and odd length.
        budget(2*n, b+1, s*time)
        count += 1
    return count


if __name__ == "__main__":
    print(graph_checks(), "walk cases and", scales(), "budget cases passed.")
