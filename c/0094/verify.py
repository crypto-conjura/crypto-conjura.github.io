"""Supplemental checks for the selective Gaussian contraction proof."""
from fractions import Fraction as F
from itertools import product
from math import erfc, exp, pi, sqrt
from random import Random
from statistics import mean


def choose(selected, chosen, remaining, quota):
    needed = quota - chosen
    return needed > 0 and (needed == remaining or selected)


def exact_quota_checks():
    for n in range(1, 9):
        for bits in product((False, True), repeat=n):
            for quota in range(n + 1):
                for h in range(1, n + 1):
                    chosen, used_guards = 0, False
                    for j, wanted in enumerate(bits):
                        take = choose(wanted if j < n - h else True, chosen, n - j, quota)
                        if j < n - h:
                            used_guards |= take != wanted
                        chosen += take
                    assert chosen == quota
                    unguarded = sum(bits[:n - h])
                    if quota - h < unguarded < quota:
                        assert not used_guards


def scalar_trial(rng, m, n, threshold, p):
    square, count = 0.0, 0
    quota = int(p * n)
    for j in range(n):
        z = rng.gauss(0, 1)
        take = choose(abs(z) >= threshold, count, n - j, quota)
        if take:
            square += z*z + rng.gammavariate((m - 1) / 2, 2) - 2*sqrt(square)*abs(z)
            count += 1
    assert count == quota
    return sqrt(square / m / count) / sqrt(m / n)


def main():
    exact_quota_checks()
    # If exp(-1/8) >= 7/8 and sqrt(2*pi) < 3, then phi(1/2) > 7/24.
    # Also exp(1/4) <= 4/3, by bounding its power series by a geometric series.
    assert (1 - F(7, 24)) * F(4, 3) == F(17, 18) < 1
    c = 0.5
    p = erfc(c / sqrt(2))
    b = 2 * exp(-c*c / 2) / sqrt(2*pi)
    limit = sqrt(p) / (2*b)
    print(f"Exact quota checks passed. Limiting upper constant {limit:.8f}.")
    rng = Random(94)
    for m, n in ((300, 1200), (1000, 5000), (2000, 20000)):
        ratios = [scalar_trial(rng, m, n, c, p) for _ in range(20)]
        print(f"m={m}, n={n}, mean={mean(ratios):.5f}, max={max(ratios):.5f}")


if __name__ == "__main__":
    main()
