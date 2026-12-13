"""Check the stopped second-moment proof on exact finite martingale trees."""
from fractions import Fraction as F
from itertools import product
from random import Random


def verify(n, probabilities, terminal):
    levels = [None] * (n + 1)
    levels[n] = list(map(F, terminal))
    for j in range(n - 1, -1, -1):
        p = probabilities[j]
        levels[j] = [(1 - p) * l + p * r for l, r in zip(
            levels[j + 1][::2], levels[j + 1][1::2])]
    mu = levels[0][0]
    if mu > F(1, 2):
        levels = [[1 - x for x in row] for row in levels]
        mu = 1 - mu
    prob_h = prob_k = prob_jump = prob_hj = second = increment_second = F(0)
    for bits in product((0, 1), repeat=n):
        node, weight, values = 0, F(1), [mu]
        for i, bit in enumerate(bits):
            node = 2 * node + bit
            weight *= probabilities[i] if bit else 1 - probabilities[i]
            values.append(levels[i + 1][node])
        jumps = [b - a for a, b in zip(values, values[1:])]
        selected = [36 * n * d**2 >= 1 for d in jumps]
        cross = next((i for i, value in enumerate(values) if 3 * value >= 1), n + 1)
        mid = cross <= n and 3 * values[cross] <= 2
        over = cross <= n and not mid
        hit = any(selected)
        retained = [d for j, d in enumerate(jumps, 1)
                    if mid and cross < j and not any(selected[:j - 1])]
        second += weight * sum(retained)**2
        increment_second += weight * sum(d**2 for d in retained)
        prob_h += weight * mid
        prob_k += weight * over
        prob_jump += weight * hit
        prob_hj += weight * (mid and hit)
        assert not over or hit
    assert second == increment_second
    assert F(1, 9) * (prob_h - prob_hj) <= second <= F(1, 36) * prob_h + prob_hj
    assert mu <= prob_h + prob_k and F(3, 40) * mu <= prob_jump
    return mu


def main():
    count = 0
    for n in range(1, 4):
        for values in product((0, 1), repeat=2**n):
            verify(n, [F(1, 2)] * n, values)
            count += 1
    rng = Random(300)
    for _ in range(96):
        n = rng.randint(2, 8)
        p = [F(rng.randint(1, 15), 16) for _ in range(n)]
        verify(n, p, [rng.randrange(2) for _ in range(2**n)])
        count += 1
    mu = verify(8, [F(1, 1024)] * 8, [0] * 255 + [1])
    assert mu == F(1, 2**80)
    print(f"Verified {count + 1} rational trees, including mean 2^-80.")


if __name__ == "__main__":
    main()
