"""Exact checks for pages 3 and 4. No security or priority claim."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
from math import factorial


def tv(a, b):
    assert sum(a.values()) == sum(b.values()) == 1
    return sum(abs(a.get(i, 0) - b.get(i, 0)) for i in a.keys() | b.keys()) / 2


def normalize(counts):
    total = sum(counts.values())
    return {k: F(v, total) for k, v in counts.items()}


def experiment(p):
    # A set bit denotes an accepting position (hash value zero).
    tables = range(1 << p)
    coords = range(p)
    programmed = Counter()
    for x in tables:
        for i in coords:
            programmed[x | (1 << i), i] += 1
    simulated = normalize(programmed)
    searches = [Counter() for _ in range(p + 1)]
    for x in tables:
        for order in permutations(coords):
            answer = None
            for length, i in enumerate(order, 1):
                if answer is None and (x >> i) & 1:
                    answer = i
                searches[length][x, answer] += 1
    reference = normalize(searches[p])
    distance = tv(reference, simulated)
    prediction = sum(abs(2 * x.bit_count() - p) for x in tables)
    assert distance == F(prediction, 2 * p * len(tables))
    assert 4 * p * distance**2 <= 1
    assert reference[0, None] == F(1, 1 << p)
    for x in tables:
        s = x.bit_count()
        for i in coords:
            if (x >> i) & 1:
                assert reference[x, i] == F(1, s * len(tables))
                assert simulated[x, i] == F(2, p * len(tables))
    for size in range(1, p + 1):
        capped = normalize(searches[size])
        failure = F(1, 1 << size)
        assert sum(v for (x, i), v in capped.items() if i is None) == failure
        assert tv(capped, reference) == failure - F(1, 1 << p)
        assert tv(capped, simulated) <= distance + failure
    return len(tables) * factorial(p)


def binary_blocks():
    for p in range(2, 128):
        n = (p - 1).bit_length()
        count = 1 << (2 * n)
        for modulus in (p, p - 1):
            q, rem = divmod(count, modulus)
            # The uniform prefix used by the reduction has the same number
            # of representatives for every residue.
            assert Counter(i % modulus for i in range(q * modulus)) == {
                v: q for v in range(modulus)
            }
            assert F(rem, count) <= F(1, 1 << n)
            assert {(i % modulus) for i in range(count)} == set(range(modulus))


if __name__ == "__main__":
    print("table/order pairs", sum(experiment(p) for p in range(1, 8)))
    binary_blocks()
    print("block parameters", 2 * 126)
