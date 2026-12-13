"""Check the sampling and counting bounds with exact arithmetic."""

from fractions import Fraction
from itertools import product
from math import comb


def check_private_coins():
    # A hidden advice bit is uniform. The rare query reveals that bit.
    # The verifier accepts a matching response except on one coin outcome.
    # On the common query alone the advice is still uniform.
    queries = (0, 1, 2)
    replies = tuple(product(range(2), repeat=len(queries)))
    draws = tuple(product(range(2), range(8)))

    def query(advice, coin):
        return advice + 1 if coin == 7 else 0

    def passed(rule, advice, coin):
        return coin != 0 and rule[query(advice, coin)] == advice

    soundness = max(
        Fraction(sum(passed(rule, a, r) for a, r in draws), len(draws))
        for rule in replies
    )
    assert soundness == Fraction(1, 2)
    for common_reply in (0, 1):
        relaxed = Fraction(
            sum(query(a, r) != 0 or (r != 0 and common_reply == a) for a, r in draws),
            len(draws),
        )
        assert relaxed <= soundness + Fraction(1, 8)
        for constant in (0, 1):
            assert all(
                not passed((common_reply, constant, constant), a, r)
                or query(a, r) != 0
                or common_reply == a
                for a, r in draws
            )


def main():
    check_private_coins()
    for bits in range(128):
        assert 2**bits * Fraction(5, 8) ** (2 * (bits + 3)) <= Fraction(1, 8)

    for size in range(1, 257):
        radius = size // 8
        ball = sum(comb(size, j) for j in range(radius + 1))
        weighted = 4**radius * Fraction(5, 4)**size
        assert ball <= weighted and weighted**4 <= 2 ** (3 * size)

    print("Checked the private-coin example, 128 trial bounds, and 256 Hamming balls.")


if __name__ == "__main__":
    main()
