"""Exhaustively check the shifted-transversal PIR identities on small grids."""

from collections import Counter
from itertools import product
from math import gcd


def query(offsets, rows, target_row, target_column):
    shift = (target_row - offsets[target_column]) % rows
    return tuple(offset if column == target_column else (offset + shift) % rows
                 for column, offset in enumerate(offsets))


def hints(db, offsets, rows, columns):
    parities = [0] * rows
    references = [0] * columns
    for address, bit in enumerate(db):
        row, column = divmod(address, columns)
        shift = (row - offsets[column]) % rows
        parities[shift] ^= bit
        if shift == 0:
            references[column] = bit
    return parities, references


def check_grid(rows, columns):
    offsets_list = list(product(range(rows), repeat=columns))
    targets = list(product(range(rows), range(columns)))
    expected = Counter(offsets_list)
    queries = {}
    for target in targets:
        queries[target] = [query(offsets, rows, *target) for offsets in offsets_list]
        assert Counter(queries[target]) == expected

    cases = 0
    for db in product(range(2), repeat=rows * columns):
        for index, offsets in enumerate(offsets_list):
            parities, references = hints(db, offsets, rows, columns)
            for target_row, target_column in targets:
                sent = queries[target_row, target_column][index]
                reply = sum(db[row * columns + column] for column, row in enumerate(sent)) % 2
                shift = (target_row - offsets[target_column]) % rows
                assert reply ^ parities[shift] ^ references[target_column] == db[target_row * columns + target_column]
                cases += 1
    return cases


def check_two_queries():
    rows = columns = 2
    seeds = list(product(range(rows), repeat=columns))
    targets = list(product(range(rows), range(columns)))
    expected = Counter(product(seeds, repeat=2))
    for first, second in product(targets, repeat=2):
        observed = Counter((query(a, rows, *first), query(b, rows, *second))
                           for a, b in product(seeds, repeat=2))
        assert observed == expected
    first = (0, 0)
    second = (1, 0)
    assert all(query(a, rows, *first) != query(a, rows, *second) for a in seeds)
    return len(targets) ** 2


def check_seed_subgroup(rows, columns):
    divisor = gcd(columns - 1, rows)
    generators = [tuple(i != j for i in range(columns)) for j in range(columns)]
    zero = (0,) * columns
    pending = [zero]
    generated = {zero}
    while pending:
        current = pending.pop()
        for generator in generators:
            translated = tuple((x + y) % rows for x, y in zip(current, generator, strict=True))
            if translated not in generated:
                generated.add(translated)
                pending.append(translated)
    expected = {seed for seed in product(range(rows), repeat=columns) if sum(seed) % divisor == 0}
    assert generated == expected
    assert len(generated) * divisor == rows**columns
    for target in product(range(rows), range(columns)):
        assert Counter(query(seed, rows, *target) for seed in generated) == Counter(expected)
    return len(generated)


def check_cached_queries():
    seeds = list(product(range(2), repeat=2))
    expected = Counter({transcript: 16 for transcript in product(seeds, repeat=3)})
    checked = 0
    for schedule in product(seeds, repeat=3):
        if len(set(schedule)) > 2:
            continue
        observed = Counter()
        for a, b, *dummy_queries in product(seeds, repeat=5):
            unused = iter((a, b))
            seen = set()
            transcript = []
            for target, dummy in zip(schedule, dummy_queries, strict=True):
                transcript.append(dummy if target in seen else query(next(unused), 2, *target))
                seen.add(target)
            observed[tuple(transcript)] += 1
        assert observed == expected
        checked += 1
    return checked


if __name__ == "__main__":
    grids = ((1, 2), (2, 1), (2, 2), (2, 3), (3, 2), (3, 3))
    total = sum(check_grid(*shape) for shape in grids)
    print(f"Checked {total:,} database/seed/target cases and exact query uniformity on {len(grids)} grids.")
    print(f"Checked {check_two_queries()} two-query schedules with fresh seeds, with a reuse counterexample.")
    subgroup_cases = sum(check_seed_subgroup(r, c) for r, c in product(range(1, 6), range(1, 6)))
    print(f"Checked the generated subgroup and privacy over {subgroup_cases:,} seeds in 25 grids.")
    print(f"Checked {check_cached_queries()} length-three schedules with at most two distinct targets.")
