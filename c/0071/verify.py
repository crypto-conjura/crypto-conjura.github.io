"""Check the local parity identities used in the correctness obstruction."""

from collections import Counter
from itertools import combinations, product


def sign(bit):
    return 1 - 2 * bit


def check_gates():
    pairs = list(product((0, 1), repeat=2))
    cases = 0
    for gate in product((0, 1), repeat=4):
        coeff = {
            (i, j): sum(sign(gate[2*a+b]) * sign((i & a) ^ (j & b)) for a, b in pairs)
            for i, j in pairs
        }
        assert sum(map(abs, coeff.values())) <= 8
        for a, b, c in product((0, 1), repeat=3):
            assert 4 * sign(c ^ gate[2*a+b]) == sum(
                coeff[i, j] * sign(c ^ (i & a) ^ (j & b)) for i, j in pairs
            )
            cases += 1
    return cases


def check_projections():
    cases = 0
    for size in range(4, 9):
        classes = [[], []]
        for word in product((0, 1), repeat=size):
            classes[sum(word) % 2].append(word)
        for width in range(4):
            for indices in combinations(range(size), width):
                projections = [
                    Counter(tuple(word[i] for i in indices) for word in words)
                    for words in classes
                ]
                assert projections[0] == projections[1]
                cases += 1
    return cases


if __name__ == "__main__":
    print(f"Checked {check_gates()} gate/assignment pairs.")
    print(f"Checked {check_projections()} projections of even and odd inputs.")
