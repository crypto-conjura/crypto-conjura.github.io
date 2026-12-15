"""Finite checks for the fixed-budget note. Run with python3, no dependencies."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import prod


def convolve(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return tuple(result)


def trees(labels, weights):
    # Each mask is a set of two-bit inputs. All masses below use the
    # unnormalized integer weights, including at intermediate nodes.
    def guess(mask):
        return max(sum(w for x, w in enumerate(weights)
                       if mask & (1 << x) and labels[x] == bit)
                   for bit in (0, 1))

    def splits(mask):
        for query in (0b1010, 0b1100):
            a = mask & query
            if a and a != mask:
                yield a, mask ^ a

    @lru_cache(None)
    def laws(mask):
        # Only majority answers at stopping nodes are needed.
        result = {(guess(mask),)}
        for a, b in splits(mask):
            for u, v in product(laws(a), laws(b)):
                z = [0] * (1 + max(len(u), len(v)))
                for law in (u, v):
                    for c, p in enumerate(law):
                        z[c + 1] += p
                result.add(tuple(z))
        return result

    @lru_cache(None)
    def optimum(state, budget):
        # Any query in any still unresolved copy may come next.
        best = prod(guess(s) for s in state)
        if budget:
            for i, mask in enumerate(state):
                other = state[:i] + state[i + 1:]
                for a, b in splits(mask):
                    best = max(best, sum(optimum(tuple(sorted(other + (x,))),
                                                 budget - 1) for x in (a, b)))
        return best

    menu = laws(15)
    discounts = []
    for numerator in range(1, 33):
        z = F(numerator, 32)
        score = max(sum(p * z ** c for c, p in enumerate(law)) for law in menu)
        discounts.append((z, score))

    comparisons = 0
    for t in range(1, 5):
        totals = []
        for left, right in product(menu, repeat=2):
            mixture = [0] * (2 * t + 1)
            for k in range(t):
                law = (1,)
                for i in range(t):
                    law = convolve(law, left if i < k else right)
                for c, p in enumerate(law):
                    mixture[c] += p
            totals.append(mixture)
        for budget in range(2 * t + 1):
            switched = F(max(sum(m[:budget + 1]) for m in totals), t)
            interleaved = optimum((15,) * t, budget)
            # Restricting the infimum to a grid gives an upper estimate of
            # H^t. This strengthens the tested lower bound and tests the
            # upper bound only at the listed discounts.
            grid = min(score ** t / z ** budget for z, score in discounts)
            assert grid / (8 * t) <= switched <= interleaved <= grid
            comparisons += 1
    return comparisons


def sharpness():
    # At total budget one the infimum of z^(-1) (p + (1-p) z)^t
    # is attained at z = p / ((1-p) (t-1)). Compare the success
    # just below that budget with the limiting discounted bound.
    for p in (F(1, 2), F(1, 9), F(1, 2 ** 30)):
        for t in range(2, 31):
            z = p / ((1 - p) * (t - 1))
            limit = (p + (1 - p) * z) ** t / z
            assert p / (4 * t) <= p ** t / limit <= 2 * p / t


def example():
    choices = ((0, F(1, 2 ** 100)), (1, F(1, 1024)), (3, F(1)))
    for t in (2, 4, 6):
        best = max(prod(q for _, q in s) for s in product(choices, repeat=t)
                   if sum(c for c, _ in s) <= 2 * t)
        assert best == F(1, 2 ** (5 * t))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    example()
    sharpness()
    count = sum(trees(f, w) for f in product((0, 1), repeat=4)
                for w in ((1, 1, 1, 1), (1, 2, 3, 4)))
    print(count, "budgets, sharpness examples and three-choice test passed")
