"""Check the two-round experiment with exact probabilities."""

from fractions import Fraction
from itertools import product
from math import comb


def binomial_tail(m, p, lower):
    return sum(comb(m, x) * p**x * (1 - p)**(m-x) for x in range(lower, m + 1))


def optimum(m, p):
    return min(max(p**j, binomial_tail(m, p, m-j+1)) for j in range(m + 1))


def backward_threshold(m, p, rounds, budget):
    threshold = 1
    for _ in range(rounds):
        threshold = next(
            (d for d in range(m + 1)
             if binomial_tail(d, 1 - p, threshold) >= 1 - budget),
            m + 1,
        )
    return threshold


def replay_tree(m, alphabet, rounds, budget):
    """Propagate admissibility on flag patterns, without using thresholds."""
    full = (1 << m) - 1
    pattern_weights = [(pattern, (alphabet - 1)**pattern.bit_count())
                       for pattern in range(1 << m)]
    maximum = budget * alphabet**m
    allowed = {pattern for pattern in range(1, 1 << m)}
    for _ in range(rounds):
        allowed = {
            pending for pending in range(1 << m)
            if sum(weight for failures, weight in pattern_weights
                   if (pending & failures) not in allowed) <= maximum
        }
    return full in allowed


def main():
    p = Fraction(1, 8)
    m = 6
    flags = list(product((0, 1), repeat=m))
    weights = {flags_i: 7**(m - sum(flags_i)) for flags_i in flags}
    assert sum(weights.values()) == 8**m
    for first in flags:
        acceptance_count = sum(weights[second] for second in flags
                               if all(a or b for a, b in zip(first, second)))
        assert acceptance_count == 8**sum(first)
    assert sum(w for first, w in weights.items() if sum(first) >= 4) == 778
    assert optimum(m, p) == Fraction(778, 8**m) > p**3
    assert 1 - (1 - p)**2 == Fraction(15, 64) < Fraction(1, 3)
    for n in range(6, 65):
        small_p = Fraction(1, 2**n)
        assert comb(2*n, n+1) * small_p * (1 - small_p)**(n-1) > 1
    cases = 0
    for copies, alphabet, rounds, budget in product(
        range(1, 6), (2, 4, 8), range(1, 6), (Fraction(1, 8), Fraction(1, 4), Fraction(1, 2))
    ):
        threshold = backward_threshold(copies, Fraction(1, alphabet), rounds, budget)
        assert (threshold <= copies) == replay_tree(copies, alphabet, rounds, budget)
        cases += 1
    print("All 4,096 flag pairs checked. Exact optimum is 778/262144, above 1/512.")
    print("The negligible-error family passes exact checks for n = 6 through 64.")
    print(f"Backward thresholds match direct flag-tree replay in {cases} cases.")


if __name__ == "__main__":
    main()
