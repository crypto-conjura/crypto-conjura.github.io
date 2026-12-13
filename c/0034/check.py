"""Exact finite checks for the shift laws and integer reconstruction in c/0034."""
from collections import defaultdict
from fractions import Fraction as Q
from math import comb

rows = {
    1: ((1, 1), (1, 2, 1)),
    2: ((1, 2, 1), (3, 5, 5, 3)),
    3: ((1, 7, 7, 1), (5, 8, 6, 8, 5)),
}


def check_law(k):
    before = {x: Q(comb(2*k, x), 4**k) for x in range(2*k+1)}
    after = defaultdict(Q)
    for x, p in before.items():
        row = rows[k][x % 2]
        for j, mass in enumerate(row):
            after[x//2 + j] += p * Q(mass, sum(row))
    assert after == before
    even = rows[k][0]
    assert Q(even[0], sum(even)) == 1 - Q(k*comb(2*k, k), 4**k)


def check_reconstruction():
    paths = 0
    for e in range(-2, 3):
        for j in range(len(rows[2][e % 2])):
            a = e % 2 + 2 - 2*j
            f = (e - a)//2
            for l in range(len(rows[2][f % 2])):
                b = f % 2 + 2 - 2*l
                g = (f - b)//2
                assert -2 <= f <= 2 and -2 <= g <= 2
                residue = (a + 2*b + 4*(g % 2)) % 8
                assert [x for x in range(-2, 3) if x % 8 == residue] == [e]
                paths += 1
    return paths


if __name__ == "__main__":
    for k in rows:
        check_law(k)
    assert 1 - Q(4*comb(8, 4), 4**4) == -Q(3, 32)
    print("All three laws passed.", check_reconstruction(), "two-shift paths passed.")
