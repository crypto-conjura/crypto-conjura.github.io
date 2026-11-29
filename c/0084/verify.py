#!/usr/bin/env python3
"""Exhaust the orbit and exact-maximizer identities on up to five vertices."""

from collections import Counter
from itertools import combinations, permutations
from math import factorial


def verify_order(n):
    edges = list(combinations(range(n), 2))
    index = {edge: i for i, edge in enumerate(edges)}
    complete = (1 << len(edges)) - 1

    def edge(a, b):
        return 1 << index[tuple(sorted((a, b)))]

    actions = [tuple(edge(perm[a], perm[b]) for a, b in edges)
               for perm in permutations(range(n))]
    stars = [sum(edge(i, j) for j in range(n) if i != j) for i in range(n)]
    four_cycles = {edge(a, b) | edge(b, c) | edge(c, d) | edge(d, a)
                   for a, b, c, d in permutations(range(n), 4)}

    orbits = {}
    for mask in range(complete + 1):
        if mask in orbits:
            continue
        selected = [i for i in range(len(edges)) if mask >> i & 1]
        counts = Counter(sum(action[i] for i in selected) for action in actions)
        orbit = frozenset(counts)
        assert set(counts.values()) == {factorial(n) // len(orbit)}
        assert all(sum(member >> i & 1 for member in orbit) * len(edges)
                   == len(orbit) * len(selected) for i in range(len(edges)))
        orbits.update(dict.fromkeys(orbit, orbit))

    distinct_orbits = set(orbits.values())
    classified = 0
    for graph in range(complete + 1):
        signs = [1 - 2 * ((graph & mask).bit_count() % 2)
                 for mask in range(complete + 1)]
        signed = {orbit: sum(signs[mask] for mask in orbit) for orbit in distinct_orbits}
        maximizers = set()
        for orbit, total in signed.items():
            complement = orbits[complete ^ next(iter(orbit))]
            assert signed[complement] == signs[complete] * total
            if abs(total) == len(orbit):
                maximizers.update(orbit)
        assert {0, complete} <= maximizers
        if n >= 4:
            odd_square = any(signs[square] == -1 for square in four_cycles)
            mixed_degrees = len({signs[star] for star in stars}) == 2
            assert (maximizers == {0, complete}) == (odd_square and mixed_degrees)
            classified += odd_square and mixed_degrees
    print(f"n={n}: {complete + 1} graphs, {len(distinct_orbits)} mask orbits, "
          f"{classified} graphs with exactly two maximizers (classification for n>=4)")


if __name__ == "__main__":
    for order in range(2, 6):
        verify_order(order)
