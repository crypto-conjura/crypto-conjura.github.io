"""Compare every minimum matching with exact subset-DP tree optima."""

from functools import cache
from random import Random


@cache
def matchings(size):
    if not size:
        return ((),)

    def generate(indices):
        if not indices:
            yield ()
            return
        for j in range(1, len(indices)):
            for rest in generate(indices[1:j] + indices[j + 1:]):
                yield ((indices[0], indices[j]), *rest)

    return tuple(generate(tuple(range(size))))


def check(leaves, disjunctions, other, common):
    @cache
    def g(label):
        return sum(weight for mask, weight in disjunctions if label & mask)

    @cache
    def v(label):
        return sum(weight for clauses, weight in other
                   if any(label & c == c for c in clauses))

    def cost(label):
        return g(label) + v(label)

    @cache
    def label(files):
        value = 0
        for i, leaf in enumerate(leaves):
            if files >> i & 1:
                value |= leaf
        return value

    @cache
    def optimum(files):
        if files.bit_count() == 1:
            return 0
        sub = (files - 1) & files
        best = None
        while sub:
            rest = files ^ sub
            if sub < rest:
                value = optimum(sub) + optimum(rest)
                best = value if best is None else min(best, value)
            sub = (sub - 1) & files
        return cost(label(files)) + best

    root = label((1 << len(leaves)) - 1)
    d = common.bit_count()
    visited = 0

    @cache
    def maximum(nodes):
        nonlocal visited
        if len(nodes) == 1:
            return 0
        visited += 1
        candidates = {
            tuple(sorted(nodes[i] | nodes[j] for i, j in pairs))
            for pairs in matchings(len(nodes))
        }
        least = min(sum(map(cost, candidate)) for candidate in candidates)
        left = sum(map(g, nodes))
        small = sum(map(v, nodes))
        worst = 0
        for candidate in candidates:
            if sum(map(cost, candidate)) != least:
                continue
            assert sum(map(g, candidate)) <= left
            assert 2 * least <= 2 * left + small + (1 << d) * v(root)
            worst = max(worst, least + maximum(candidate))
        return worst

    height = len(leaves).bit_length() - 1
    opt = optimum((1 << len(leaves)) - 1)
    assert maximum(tuple(sorted(leaves))) <= ((1 << d) + 6) * height * opt
    return visited


if __name__ == "__main__":
    rng = Random(1618)
    visited = 0
    for n in (2, 4, 8):
        for d in (2, 3):
            common = (1 << d) - 1
            for _ in range(40):
                leaves = [rng.randrange(32) for _ in range(n)]
                disjunctions = [(rng.randrange(1, 32), rng.randrange(11)) for _ in range(5)]
                other = [([rng.randrange(1, common + 1) for _ in range(width)], rng.randrange(11))
                         for width in (1, 2, 3)]
                visited += check(leaves, disjunctions, other, common)
    print(f"240 weighted cases, {visited} reachable minimum-matching states, exact tree optima.")
