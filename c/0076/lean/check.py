"""Verify the finite tables for a 24-bit perfect anonymous 3-out-of-5 scheme."""
from itertools import combinations, permutations, product


SLOPES = (
    (0, 1, 7, 2, 5),
    (0, 1, 2, 3, 7),
    (0, 1, 6, 4, 3),
    (0, 1, 3, 6, 2),
    (0, 1, 4, 5, 7),
    (0, 1, 5, 7, 2),
    (0, 1, 5, 6, 4),
    (0, 1, 4, 3, 6),
)
BASE_SLOPES = (0, 1, 2, 3, 4)


def mul(x, y):
    """Multiply in F_2[t]/(t^3+t+1)."""
    result = 0
    for bit in range(3):
        if y >> bit & 1:
            result ^= x
        x = (x << 1) ^ (11 if x & 4 else 0)
    return result


def scalar(m, u, v, secret):
    return u ^ mul(m, v) ^ (mul(m, m) if secret else 0)


def relation(x, y, z, coeff):
    return y ^ x == mul(coeff, z ^ x)


def check():
    field = range(8)
    triples = tuple(permutations(range(5), 3))
    for i, j, k in triples:
        # Test arbitrary pick-and-order, as required by an anonymous decoder.
        expected = set(range(2, 8))
        for row in SLOPES:
            expected -= {c for c in expected if relation(row[i], row[j], row[k], c)}
        assert not expected, (i, j, k, expected)
        matches = tuple(c for c in range(2, 8) if relation(
            BASE_SLOPES[i], BASE_SLOPES[j], BASE_SLOPES[k], c))
        assert len(matches) == 1
        for u, v in product(field, repeat=2):
            zero_triple = tuple(scalar(BASE_SLOPES[p], u, v, False) for p in (i,j,k))
            assert relation(*zero_triple, matches[0])
            for coeff in range(2, 8):
                row = next(row for row in SLOPES if relation(row[i], row[j], row[k], coeff))
                one_triple = tuple(scalar(row[p], u, v, True) for p in (i,j,k))
                assert not relation(*one_triple, coeff)
    expected_pairs = set(product(field, repeat=2))
    for secret in (False, True):
        for row in SLOPES if secret else (BASE_SLOPES,):
            for i, j in combinations(range(5), 2):
                got = {(scalar(row[i], u, v, secret), scalar(row[j], u, v, secret))
                       for u, v in expected_pairs}
                assert got == expected_pairs
    print("Verified both secrets, all 60 ordered triples, all 10 pairs, and all field seeds.")
    print("A uniform 48-bit dealer seed gives two independent uniform 24-bit shares.")


if __name__ == "__main__":
    check()
