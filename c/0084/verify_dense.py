#!/usr/bin/env python3
"""Exact checks for the swap rectangle and quadratic rank estimates."""

from itertools import combinations, product


def dot(a, b):
    return (a & b).bit_count() % 2


def check_rectangles():
    for a, h in product(range(16), repeat=2):
        mixed = 0
        for s, t in product(range(2), repeat=2):
            where = tuple(2 * (i ^ s) + (j ^ t) for i, j in product(range(2), repeat=2))
            moved = sum((h >> loc & 1) << k for k, loc in enumerate(where))
            mixed ^= dot(a, moved)
        assert mixed == (a.bit_count() * h.bit_count()) % 2


def binary_rank(rows):
    pivots = {}
    for v in rows:
        while v:
            j = v.bit_length() - 1
            if j not in pivots:
                pivots[j] = v
                break
            v ^= pivots[j]
    return len(pivots)


def matrix(n, edges):
    rows = [0] * n
    for i, j in edges:
        rows[i] |= 1 << j
        rows[j] |= 1 << i
    return rows


def check_quadratic_bias():
    n = 4
    pairs = list(combinations(range(n), 2))
    for bits in range(1 << len(pairs)):
        active = [pair for j, pair in enumerate(pairs) if bits >> j & 1]
        rank = binary_rank(matrix(n, active))
        assert rank % 2 == 0
        for lin in range(1 << n):
            total = 0
            for x in range(1 << n):
                q = sum((x >> i & 1) * (x >> j & 1) for i, j in active)
                total += 1 - 2 * ((q + dot(x, lin)) % 2)
            assert abs(total) in {0, 1 << (n - rank // 2)}


def check_matching_average(m):
    pairs = list(combinations(range(2 * m), 2))
    matching = [(2 * i, 2 * i + 1) for i in range(m)]
    rest = [edge for edge in pairs if edge not in matching]
    for bits in range(1 << len(rest)):
        fixed = [pair for j, pair in enumerate(rest) if bits >> j & 1]
        total = 0
        for chosen in range(1 << m):
            active = fixed + [pair for j, pair in enumerate(matching) if chosen >> j & 1]
            rank = binary_rank(matrix(2 * m, active))
            assert rank % 2 == 0
            total += 1 << (m - rank // 2)
        # Total divided by 4^m is the mean of 2^{-rank/2}.
        assert total <= 3**m
    return 1 << len(rest)


if __name__ == "__main__":
    check_rectangles()
    check_quadratic_bias()
    count = check_matching_average(3)
    print("Checked all 256 rectangle pairs and all 1,024 four-bit quadratic biases.")
    print(f"Checked the rank expectation for all {count} off-matching patterns on six switches.")
