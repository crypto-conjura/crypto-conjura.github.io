"""Replay the histogram identities on small exact rational laws."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb, prod
from random import Random


def histogram(items, alphabet_size):
    return tuple(items.count(i) for i in range(alphabet_size))


def histograms(alphabet_size, size):
    return [
        histogram(items, alphabet_size)
        for items in combinations_with_replacement(range(alphabet_size), size)
    ]


def convolve(left, right, degree_limit):
    result = Counter()
    for u, a in left.items():
        for v, b in right.items():
            if sum(u) + sum(v) <= degree_limit:
                result[tuple(x + y for x, y in zip(u, v))] += a * b
    return dict(result)


def powers(poly, exponent, degree_limit, zero):
    result = [{zero: Fraction(1)}]
    for _ in range(exponent):
        result.append(convolve(result[-1], poly, degree_limit))
    return result


def difference(left, right):
    return {u: left.get(u, 0) - right.get(u, 0) for u in left.keys() | right.keys()}


def norm(poly):
    return sum(map(abs, poly.values()))


def shift(poly, t, degree_limit):
    shifted = Counter()
    for u, mass in poly.items():
        for v in product(*(range(m + 1) for m in u)):
            degree = sum(v)
            if degree <= degree_limit:
                shifted[v] += mass * t**degree * prod(comb(a, b) for a, b in zip(u, v))
    return dict(shifted)


def check_selection():
    cases = 0
    for alphabet_size, size in product(range(1, 4), range(1, 7)):
        t = Fraction(1, 3 * size)
        for u in histograms(alphabet_size, size):
            occurrences = [i for i, count in enumerate(u) for _ in range(count)]
            expansion = shift({u: 1}, t, size)
            for j in range(size + 1):
                sampled = Counter(
                    histogram([occurrences[i] for i in indices], alphabet_size)
                    for indices in combinations(range(size), j)
                )
                degree = {v: weight for v, weight in expansion.items() if sum(v) == j}
                assert degree == {v: count * t**j for v, count in sampled.items()}
                assert sum(degree.values()) == comb(size, j) * t**j
                cases += 1
    return cases


def check_law_pair(mu, nu, k, clients):
    zero = (0,) * len(next(iter(mu)))
    total = k * clients
    t = Fraction(1, 3 * total)
    mu_c = powers(mu, clients, total, zero)[-1]
    nu_c = powers(nu, clients, total, zero)[-1]
    eps = norm(difference(mu_c, nu_c)) / 2
    delta = norm(difference(mu, nu)) / 2

    a = powers(shift(mu, t, k), clients, k, zero)
    b = powers(shift(nu, t, k), clients, k, zero)
    observed = difference(a[-1], b[-1])
    assert observed == difference(shift(mu_c, t, k), shift(nu_c, t, k))
    assert norm(observed) <= eps

    q = Counter()
    for j in range(clients):
        q.update(convolve(a[j], b[clients - 1 - j], k))
    q = {u: v / clients for u, v in q.items()}
    assert norm(difference(q, {zero: 1})) <= Fraction(1, 2)
    f = difference(a[1], b[1])
    fq = convolve(f, q, k)
    assert not any(difference(observed, {u: clients * v for u, v in fq.items()}).values())
    assert norm({u: v for u, v in f.items() if sum(u) == k}) == 2 * t**k * delta
    assert clients * t**k * delta <= eps
    if k == 1:
        assert delta <= eps


def check_power_inequality():
    rng = Random(68)
    cases = 0
    for alphabet_size, k, clients in product(range(1, 4), range(1, 4), range(1, 5)):
        support = histograms(alphabet_size, k)
        laws = []
        for _ in range(4):
            weights = [rng.randint(1, 8) for _ in support]
            laws.append({u: Fraction(w, sum(weights)) for u, w in zip(support, weights)})
        laws.extend(({support[0]: Fraction(1)}, {support[-1]: Fraction(1)}))
        for mu, nu in zip(laws[::2], laws[1::2]):
            check_law_pair(mu, nu, k, clients)
            cases += 1
    return cases


if __name__ == "__main__":
    print(f"Checked {check_selection():,} exact selection identities.")
    print(f"Checked {check_power_inequality():,} rational histogram-power comparisons.")
