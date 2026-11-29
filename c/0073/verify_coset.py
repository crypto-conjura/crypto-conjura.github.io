"""Exact finite checks for the coset zero-support addendum."""

from fractions import Fraction as F
from itertools import product


def compositions(total, length):
    if length == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for tail in compositions(total - first, length - 1):
            yield (first, *tail)


class Group:
    def __init__(self, *moduli):
        self.elts = tuple(product(*(range(m) for m in moduli)))
        positions = {element: i for i, element in enumerate(self.elts)}
        self.sum = tuple(tuple(positions[tuple((x+y) % m for x, y, m in zip(a, b, moduli))]
                               for b in self.elts) for a in self.elts)
        self.neg = tuple(positions[tuple(-x % m for x, m in zip(a, moduli))] for a in self.elts)
        self.size = len(self.elts)

    def convolution(self, a, b):
        out = [0] * self.size
        for i, weight in enumerate(a):
            if weight:
                for j, other in enumerate(b):
                    out[self.sum[i][j]] += weight * other
        return out


def normalized_trials(group, total):
    laws = list(compositions(total, group.size))
    checked = 0
    for a in laws:
        if a[0]:
            continue
        for b in laws:
            if b[0] or any(w and b[group.neg[i]] for i, w in enumerate(a)):
                continue
            summed = group.convolution(a, b)
            assert summed[0] == 0
            distance = sum(total * abs(u-v) + abs(w-total*u) for u, v, w in zip(a, b, summed))
            assert 24*distance > total**2
            checked += 1
    return checked


def quotient_control():
    # The zero-input sum has support {0,3} and unequal weights.
    group, quotient = Group(6), Group(3)
    a = ((F(1, 3), 0, 0, F(2, 3), 0, 0), (0, 1, 0, 0, 0, 0))
    b = ((1, 0, 0, 0, 0, 0), (0, 1, 0, 0, 0, 0))

    def project(law):
        return [law[i] + law[i+3] for i in range(3)]

    for x, y in product(range(2), repeat=2):
        full = group.convolution(a[x], b[y])
        assert project(full) == quotient.convolution(project(a[x]), project(b[y]))
        if x or y:
            assert full[0] == full[3] == 0
        else:
            assert {i for i, w in enumerate(full) if w} == {0, 3}
    assert project(a[0]) == project(b[0]) == [1, 0, 0]


if __name__ == "__main__":
    quotient_control()
    groups = [Group(n) for n in range(2, 8)] + [Group(2, 2), Group(2, 4)]
    checked = sum(normalized_trials(group, 5) for group in groups)
    print(f"{checked:,} exact normalized pairs and 4 coset quotient cases passed.")
