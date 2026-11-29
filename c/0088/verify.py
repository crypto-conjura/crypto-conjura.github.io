"""Replay the matrix relation and a finite affine-support control."""

from fractions import Fraction
from itertools import combinations


def act(row, matrix):
    return ((matrix[0] if row & 1 else 0)
            ^ (matrix[1] if row & 2 else 0)
            ^ (matrix[2] if row & 4 else 0))


def multiply(left, right):
    return tuple(act(row, right) for row in left)


def main():
    identity = (1, 2, 4)
    a, b, c = (1, 3, 4), (1, 2, 6), (5, 2, 4)
    turn = multiply(multiply(a, c), b)
    cube = multiply(multiply(turn, turn), turn)
    assert all(i ^ j ^ k == 0 for i, j, k in zip(identity, turn, cube))

    tested = 0
    for size in (1, 2, 4):
        for values in combinations(range(1, 8), size):
            support = set(values)
            if any(x ^ y ^ z not in support for x, y, z in combinations(values, 3)):
                continue
            translates = [{act(x, matrix) for x in support} for matrix in (identity, a, b, c)]
            distances = [1 - Fraction(len(left & right), size)
                         for left, right in combinations(translates, 2)]
            assert max(distances) >= Fraction(1, 2)
            assert sum(distances) >= Fraction(3, 2)
            tested += 1
    print(f'Matrix identity and all {tested} nonzero affine supports for one row passed.')


if __name__ == '__main__':
    main()
