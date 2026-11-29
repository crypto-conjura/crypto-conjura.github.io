"""Check every greedy tie and compute the optimum on small instances."""

from functools import cache
from itertools import combinations


def verify(k):
    left = (1 << k) - 1
    full = (1 << (2 * k)) - 1
    # All query probabilities are expressed in units of 1/(2k^2).
    big_weight = (2 * k - 1) * k

    @cache
    def cost(mask):
        a, b = mask & left, mask >> k
        fires = any(a >> i & 1 and b >> j & 1
                    for i in range(k) for j in range(k) if i != j)
        return big_weight * fires + (a | b).bit_count()

    @cache
    def greedy_minimum(parts):
        if len(parts) == 1:
            return 0
        pairs = list(combinations(parts, 2))
        least = min(cost(x | y) for x, y in pairs)
        return least + min(
            greedy_minimum(tuple(sorted((set(parts) - {x, y}) | {x | y})))
            for x, y in pairs if cost(x | y) == least
        )

    @cache
    def optimum(mask):
        if mask.bit_count() == 1:
            return 0
        choices = []
        sub = (mask - 1) & mask
        while sub:
            other = mask ^ sub
            if sub < other:
                choices.append(optimum(sub) + optimum(other))
            sub = (sub - 1) & mask
        return cost(mask) + min(choices)

    def layer_cost(nodes):
        if len(nodes) == 1:
            return 0
        choices = list(matchings(nodes))
        best = min(sum(cost(x | y) for x, y in pairs) for pairs in choices)
        return best + min(layer_cost(tuple(x | y for x, y in pairs))
                          for pairs in choices
                          if sum(cost(x | y) for x, y in pairs) == best)

    pieces = tuple(1 << i for i in range(2 * k))
    greedy = greedy_minimum(pieces)
    opt = optimum(full)
    assert opt > 0 and 4 * greedy >= (k - 1) * opt
    assert greedy >= (k - 1) * big_weight
    assert opt < 4 * k * k
    if k in (2, 4):
        assert layer_cost(pieces) >= (k - 1) * big_weight
    return greedy_minimum.cache_info().currsize


def matchings(nodes):
    if not nodes:
        yield ()
        return
    for j in range(1, len(nodes)):
        for rest in matchings(nodes[1:j] + nodes[j + 1:]):
            yield ((nodes[0], nodes[j]), *rest)


if __name__ == "__main__":
    cases = {k: verify(k) for k in range(2, 7)}
    print("Checked every greedy tie via reachable partitions:", cases)
    print("Computed exact optima and checked both full layered-matching cases.")
