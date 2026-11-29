"""Screen the exceptional punctures using intersections with affine functions on 5-flats."""

from argparse import ArgumentParser
from itertools import combinations, permutations
from pathlib import Path
import re


def orbit_count():
    """Burnside count for seven extra points, independent of the prefix search."""
    odd_sets = {x for x in range(128) if x.bit_count() in (3, 5, 7)}
    fixed_sum = 0
    group_order = 0
    for perm in permutations(range(7)):
        seen = set()
        subsets = [1] + [0] * 7
        for start in odd_sets:
            if start in seen:
                continue
            length = 0
            x = start
            while x not in seen:
                seen.add(x)
                length += 1
                x = sum(1 << perm[i] for i in range(7) if x & (1 << i))
            assert x == start
            for k in range(7, length-1, -1):
                subsets[k] += subsets[k-length]
        fixed_sum += subsets[7]
        group_order += 1
    assert fixed_sum % group_order == 0
    return fixed_sum // group_order


def planes():
    halves = [sum(1 << p for p in range(64) if (a & p).bit_count() % 2 == 0)
              for a in range(64)]
    for a in range(1, 64):
        for hyperplane in (halves[a], halves[0] ^ halves[a]):
            subspaces = tuple(hyperplane & halves[b] for b in range(1, 64) if b < (b ^ a))
            assert len(subspaces) == 31
            yield hyperplane, (*subspaces, *(hyperplane ^ v for v in subspaces))


def triples(punctures, hyperplane, halves):
    allowed = {v for v in halves if (v & punctures).bit_count() <= 2} | {hyperplane}
    return {tuple(sorted((u, v, u ^ v))) for u, v in combinations(allowed, 2) if u ^ v in allowed}


def exclude(punctures, minimum_size):
    constraints = [triples(punctures, h, halves) for h, halves in planes()
                   if (h & punctures).bit_count() >= minimum_size]
    constraints.sort(key=len)
    keep = ((1 << 64) - 1) ^ punctures
    steps = 0

    def search(span, remaining):
        nonlocal steps
        steps += 1
        best, choices = None, None
        removed = set()
        for i in remaining:
            if any(all(v in span for v in triple) for triple in constraints[i]):
                removed.add(i)
                continue
            viable = []
            for triple in constraints[i]:
                cosets = {0, *triple}
                if any(0 < ((x ^ y) & keep).bit_count() < 14 for x in cosets for y in span):
                    continue
                viable.append(triple)
            if not viable:
                return True
            if choices is None or len(viable) < len(choices):
                best, choices = i, viable
        if choices is None:
            return False
        remaining = remaining - removed - {best}
        return all(search({u ^ v for u in span for v in (0, *triple)}, remaining) for triple in choices)

    success = search({0}, set(range(len(constraints))))
    return success, steps


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("orbit_log", type=Path)
    parser.add_argument("--minimum-size", type=int, default=9)
    args = parser.parse_args()
    log = args.orbit_log.read_text()
    candidates = [line.removeprefix("Passing set:").split()
                  for line in log.splitlines() if line.startswith("Passing set:")]
    expected = orbit_count()
    assert expected == 65_788 and f"{expected} orbits on 7 extra points" in log
    tally = re.search(r"(\d+) orbits have a bad 5-space from a hyperplane\. (\d+) pass this test\.", log)
    assert tally and tuple(map(int, tally.groups())) == (expected - 18, 18)
    assert len(candidates) == 18 and len({tuple(c) for c in candidates}) == 18
    print(f"Burnside independently confirms {expected:,} basis-normalized orbits.", flush=True)
    excluded = 0
    for i, candidate in enumerate(candidates, 1):
        mask = sum(1 << int(v) for v in candidate)
        assert mask.bit_count() == 14
        success, steps = exclude(mask, args.minimum_size)
        excluded += success
        print(f"Case {i:02d}: {'excluded' if success else 'survives'}, {steps} branches", flush=True)
    print(f"Excluded {excluded}/{len(candidates)} exceptional puncture patterns.")
    if excluded != len(candidates):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
