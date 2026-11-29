"""Exact holdout identities for every binary oracle and depth-two query tree on four points."""

from itertools import product


SIZE = 4


def trees(depth):
    leaves = [0, 1]
    if depth == 0:
        return leaves
    subtrees = trees(depth - 1)
    return leaves + [(u, left, right) for u in range(SIZE)
                     for left, right in product(subtrees, repeat=2)]


def run(tree, oracle, held):
    """Return the output or the first held entry, and the distinct queries before it."""
    seen = 0
    while isinstance(tree, tuple):
        point, left, right = tree
        bit = 1 << point
        if held & bit:
            return 0, point, seen
        seen |= bit
        tree = right if oracle[point] else left
    return tree, None, seen


def verify():
    checked = 0
    for budget in range(3):
        denominator = 2 * (budget + 1)
        target = denominator ** (SIZE - 1)
        # The holdout probability times the run's weight, with common
        # denominator denominator**SIZE. Only entries in unmasked space
        # can have been queried before termination or the first block.
        weights = {
            (held_count, seen_count):
                denominator ** seen_count * (denominator - 1) **
                (SIZE - held_count - seen_count)
            for held_count in range(SIZE + 1)
            for seen_count in range(SIZE - held_count + 1)
        }
        for tree in trees(budget):
            for oracle in product(range(2), repeat=SIZE):
                true_output, _, true_queries = run(tree, oracle, 0)
                stopped = [0] * SIZE
                returned = [0] * SIZE
                for held in range(1 << SIZE):
                    output, blocked, seen = run(tree, oracle, held)
                    visited = seen.bit_count()
                    assert denominator ** visited <= 2 * (denominator - 1) ** visited
                    weight = weights[held.bit_count(), visited]
                    if blocked is not None:
                        stopped[blocked] += weight
                    elif output:
                        for point in range(SIZE):
                            if held & (1 << point):
                                returned[point] += weight
                for point in range(SIZE):
                    hit = bool(true_queries & (1 << point))
                    assert stopped[point] == target * hit
                    assert returned[point] == target * (true_output and not hit)
                    checked += 2
    print(f"{checked:,} exact holdout identities passed.")


if __name__ == "__main__":
    verify()
