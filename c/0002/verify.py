"""Replay the path witness and the published subbirthday comparison."""

from fractions import Fraction
from itertools import product
from math import isqrt, prod


def count_path(size, left, right):
    return sum(
        x ^ y == left and y ^ z == right and len({x, y, z}) == 3
        for x, y, z in product(range(size), repeat=3)
    )


def main():
    for size in (2, 4, 8, 16):
        for left, right in product(range(1, size), repeat=2):
            # Unequal nonzero labels give a positive control for distinct offsets.
            expected = 0 if left == right else size
            assert count_path(size, left, right) == expected
    print("Path counts match for every pair of nonzero labels over 1–4 bits.")

    steps = 0
    for bits in range(1, 17):
        size = 1 << bits
        width = isqrt(size)
        for occupied in range(width):
            factors = []
            for added in range(1, width - occupied + 1):
                factors.append(size - occupied - added + 1)
                # Compare 1 - occupied*added/size with the falling product.
                assert (size - occupied * added) * size ** (added - 1) >= prod(factors)
                steps += 1
    for multiplier in (0, 1, 10, 100, 10**6):
        size = 1 << max(2, (9 * multiplier).bit_length())
        assert size >= 4 and size > 9 * multiplier
        assert Fraction(size * (size - 1) * (size - 2), size**2) * (
            1 - Fraction(9 * multiplier, size)
        ) > 0
    print(f"The subbirthday product comparison passes {steps:,} exact cases.")


if __name__ == "__main__":
    main()
