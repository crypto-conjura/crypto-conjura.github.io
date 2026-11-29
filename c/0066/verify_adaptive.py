"""Exact finite replay of adaptive probe-set and lazy-stream counting."""

from itertools import combinations, product
from math import comb


def evaluate(read, x, policy, words):
    first = (x + policy) % words
    a = read(first)
    second = (x * (policy + 1) + (a + 1) * (policy + 2)) % words
    b = read(second)
    return a, b, (a ^ b ^ x) % 2


def actual(key, inputs, policy):
    touched = set()

    def read(address):
        touched.add(address)
        return key[address]

    output = tuple(evaluate(read, x, policy, len(key)) for x in inputs)
    return output, touched


def simulated(words, stream, inputs, policy):
    assigned = {}
    remaining = iter(stream)

    def read(address):
        if address not in assigned:
            assigned[address] = next(remaining)
        return assigned[address]

    out = []
    try:
        for x in inputs:
            out.append(evaluate(read, x, policy, words))
    except StopIteration:
        return None
    return tuple(out)


def check():
    cases = 0
    for words in range(2, 6):
        keys = tuple(product(range(2), repeat=words))
        universe = range(8)
        for policy in range(6):
            bins = comb(words, 2)
            for key in keys:
                classes = {}
                for x in universe:
                    _, probed = actual(key, (x,), policy)
                    padding = sorted(set(range(words)) - probed)[:2-len(probed)]
                    prefix = frozenset(probed | set(padding))
                    classes[prefix] = classes.get(prefix, 0) + 1
                assert len(classes) <= bins
                assert bins * max(classes.values()) >= len(universe)
            for count in (1, 2, 3):
                for inputs in combinations(universe, count):
                    possible = set()
                    for key in keys:
                        out, probed = actual(key, inputs, policy)
                        if len(probed) <= 2:
                            possible.add(out)
                    streams = {simulated(words, seq, inputs, policy)
                               for seq in product(range(2), repeat=2)}
                    assert possible == streams - {None}
                    assert len(possible) <= 4
                    cases += 1
    print(f"{cases:,} exact adaptive output-support cases passed.")


if __name__ == "__main__":
    check()
