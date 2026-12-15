"""Exact finite checks for VOLE read costs. Run with Python 3."""
from collections import Counter
from itertools import combinations, product
from functools import reduce
from operator import xor


def four_roots():
    # F4 uses the binary basis 1, omega. Only binary scalings are needed.
    for delta in range(4):
        pairs = Counter()
        views = Counter()
        for roots in product(range(2), repeat=4):
            u = sum(roots) % 2
            v = reduce(xor, (a * bit for a, bit in enumerate(roots)))
            w = reduce(xor, ((a ^ delta) * bit for a, bit in enumerate(roots)
                             if a != delta))
            assert w == v ^ (delta * u)
            pairs[u, v] += 1
            views[roots[:delta] + roots[delta+1:], u] += 1
        assert len(pairs) == 8 and set(pairs.values()) == {2}
        assert len(views) == 16 and set(views.values()) == {1}


def blocks():
    # Assign one distinct middle-layer subset per scalar. Put a root in
    # all blocks outside its subset. Each receiver misses exactly one root.
    for n in range(2, 13):
        sets = list(map(set, combinations(range(n), n//2)))
        roots = set(range(len(sets)))
        source = [{i for i, s in enumerate(sets) if j not in s}
                  for j in range(n)]
        assert set.union(*source) == roots
        for i, s in enumerate(sets):
            assert set.union(*(source[j] for j in s)) == roots - {i}


def adaptive():
    # Enumerate every deterministic tree reading up to two distinct bits
    # on three independent roots, recording the actual transcript.
    points = range(8)
    trees = [{}]
    for first in range(3):
        choices = [i for i in range(3) if i != first] + [None]
        for second in product(choices, repeat=2):
            fibers = {}
            for x in points:
                bit = x >> first & 1
                path = [first]
                if second[bit] is not None:
                    path.append(second[bit])
                key = tuple((i, x >> i & 1) for i in path)
                fibers.setdefault(key, []).append(x)
            trees.append(fibers)
    trees[0][()] = list(points)
    cases = changed_path = 0
    for tree in trees:
        for path, fiber in tree.items():
            unread = [i for i in range(3) if i not in dict(path)]
            assert len(fiber) == 2**len(unread)
            assert all(x ^ (1 << i) in fiber for i in unread for x in fiber)
        for values in product(range(2), repeat=8):
            for path, fiber in tree.items():
                unread = [i for i in range(3) if i not in dict(path)]
                flips = sum(values[x] != values[x ^ (1 << i)]
                            for x in fiber for i in unread)
                redraw = sum(values[x] != values[y] for x in fiber for y in fiber)
                assert 2 * redraw <= len(fiber) * flips
            cases += 1
        for other in trees:
            a = {x: set(dict(p)) for p, xs in tree.items() for x in xs}
            b = {x: set(dict(p)) for p, xs in other.items() for x in xs}
            for x, i in product(points, range(3)):
                y = x ^ (1 << i)
                if i not in b[x]:
                    assert b[y] == b[x]
                    changed_path += a[x] != a[y]
    assert changed_path
    print(len(trees), "trees,", cases, "tree/function pairs,",
          changed_path, "sender path changes on receiver-unread bits")


def fresh():
    # One root varied four ways, two binary slots. Compare the probability
    # of predicting all active bits with the empirical disagreement score.
    hits = total = 0
    for rows in product(range(16), repeat=4):
        flags, score = {}, 0
        for j in range(2):
            u = [(r >> (2*j)) & 1 for r in rows]
            v = [(r >> (2*j+1)) & 1 for r in rows]
            score += sum(a != b for a, b in product(u, repeat=2))
            if len(set(u)) > 1:
                k = next(i for i in range(4) if u[i] != u[0])
                flags[j] = v[0] ^ v[k]
        total += 1
        if not flags:
            assert score == 0
            continue
        successful = 0
        for delta in product(range(2), repeat=2):
            guessed = all(delta[j] == b for j, b in flags.items())
            successful += guessed
            fixed = all(len({((r >> (2*j+1)) & 1) ^
                             (delta[j] * ((r >> (2*j)) & 1)) for r in rows}) == 1
                        for j in range(2))
            if fixed:
                assert guessed
                hits += 1
        # Scale by 16 ordered pairs and four possible scalar vectors.
        assert successful * score <= 4 * 16 // 4
    assert hits
    print(total, "two-slot tables,", hits, "nonconstant fixed-receiver cases")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    four_roots()
    blocks()
    adaptive()
    fresh()
    print("Four-key laws and middle-layer constructions through 12 blocks passed.")
