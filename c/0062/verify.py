"""Replay the three-query split and check the path-law identity on small tori."""

from collections import Counter
from itertools import product


def move(point, delta, side):
    return ((point[0] + delta[0]) % side, (point[1] + delta[1]) % side)


def append(path, delta, side, label, repair):
    proposed = move(path[-1], delta, side)
    if repair and proposed in path:
        loop = path[path.index(proposed):]
        proposed = min(loop, key=label)
        while proposed in path:
            proposed = move(proposed, (0, 1), side)
    path.append(proposed)


def three_query_split():
    side = 5
    a, b, c, u = (0, 0), (1, 0), (0, 4), (0, 1)
    order = {u: 0, a: 1, b: 2, c: 3}
    moves = {a: (1, 0), c: (1, 1), b: (-1, 0)}
    left, right = [a], [c]
    for path in (left, right):
        for _ in range(2):
            append(path, moves[path[-1]], side, order.__getitem__, True)
    assert left == [a, b, u] and right == [c, b, a]
    assert min(left, key=order.__getitem__) == u and min(right, key=order.__getitem__) == a


def compare_path_laws(side, width, queries):
    assert side > queries

    def label(point):
        return point[0] * side + point[1]

    steps = tuple(product(range(-width, width + 1), repeat=2))
    ordinary, repaired = Counter(), Counter()
    repeats = 0
    for offsets in product(steps, repeat=queries - 1):
        paths = [[(0, 0)], [(0, 0)]]
        for delta in offsets:
            for repair, path in enumerate(paths):
                append(path, delta, side, label, repair)
        plain, fresh = paths
        ordinary[tuple(plain)] += 1
        repaired[tuple(fresh)] += 1
        repeats += len(set(plain)) < queries
        assert len(set(fresh)) == queries
        if len(set(plain)) == queries:
            assert fresh == plain
    distance_twice = sum(abs(ordinary[path] - repaired[path])
                         for path in ordinary.keys() | repaired.keys())
    assert distance_twice == 2 * repeats
    return sum(ordinary.values())


if __name__ == "__main__":
    three_query_split()
    count = sum(compare_path_laws(*case) for case in ((5, 1, 4), (7, 2, 3), (4, 2, 3)))
    print(f"Three-query split and exact path-law identity passed on {count:,} step sequences.")
