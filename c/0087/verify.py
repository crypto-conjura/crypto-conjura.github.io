#!/usr/bin/env python3
"""Check the mask-space criterion and enumerate one complete protocol."""

from collections import Counter
from functools import reduce
from itertools import combinations, product
from operator import xor
from random import Random


def rank(vectors):
    pivots = {}
    for v in vectors:
        while v:
            bit = v.bit_length() - 1
            if bit not in pivots:
                pivots[bit] = v
                break
            v ^= pivots[bit]
    return len(pivots)


def observations(mask, coalition):
    local = sum((mask >> i & 1) << j for j, i in enumerate(coalition))
    prefix = sum(((mask & ((1 << i) - 1)).bit_count() % 2) << j
                 for j, i in enumerate(coalition))
    return local, prefix


def coalitions(n, t):
    return [c for k in range(t + 1) for c in combinations(range(n), k)]


def passes(n, t, maps):
    base = [(1 << i) | (1 << (n - 1)) for i in range(n - 1)]
    for group in coalitions(n, t):
        k = len(group)
        baseline = [observations(v, group) for v in base]
        needed = rank((local << k) | prefix for local, prefix in baseline)
        needed -= rank(local for local, _ in baseline)

        joint = []
        for dealer, columns in enumerate(maps):
            if dealer in group:
                continue
            for column in columns:
                local, prefix = observations(column, group)
                joint.append((local << ((dealer + 1) * k)) | prefix)
        if rank(joint) - rank(v >> k for v in joint) != needed:
            return False
    return True


def sample_maps(random, n, t, d):
    def even_vector():
        v = random.getrandbits(n - 1)
        return v | ((v.bit_count() % 2) << (n - 1))
    return [[even_vector() for _ in range(d)] for _ in range(2 * t)]


def check_complete_views(n, t, maps):
    possibilities = [[reduce(xor, (v for j, v in enumerate(columns) if seed >> j & 1), 0)
                      for seed in range(1 << len(columns))] for columns in maps]
    seed_sets = [range(len(values)) for values in possibilities]
    trials = 0
    for group in coalitions(n, t):
        view_law = Counter()
        for seeds in product(*seed_sets):
            masks = [values[seed] for values, seed in zip(possibilities, seeds)]
            local = tuple(observations(v, group)[0] for v in masks)
            known_seeds = tuple(seeds[i] for i in group if i < len(seeds))
            total_mask = reduce(xor, masks, 0)
            assert total_mask.bit_count() % 2 == 0
            prefix = observations(total_mask, group)[1]
            view_law[known_seeds, local, prefix] += 1

        first = {}
        for input_word in range(1 << n):
            chosen, prefix = observations(input_word, group)
            output = input_word.bit_count() % 2
            final = Counter({(seeds, local, masked ^ prefix): count
                             for (seeds, local, masked), count in view_law.items()})
            assert final == first.setdefault((chosen, output), final)
            trials += 1
    return trials


def main():
    random = Random(872026)
    assert not passes(5, 2, [[0]] * 4)
    for n, t, d in ((5, 2, 2), (18, 2, 9), (24, 3, 10), (24, 4, 11)):
        for _ in range(100):
            maps = sample_maps(random, n, t, d)
            if passes(n, t, maps):
                break
        else:
            raise ValueError(f"No passing fixture for n={n}, t={t}, d={d}")
        print(f"n={n}, t={t}: all {len(coalitions(n, t))} coalition ranks passed")
        if n == 5:
            count = check_complete_views(n, t, maps)
            print(f"Exhausted the exact transcript law for {count} input/coalition pairs.")


if __name__ == "__main__":
    main()
