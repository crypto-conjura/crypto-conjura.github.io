"""Replay the c/0059 cutoff comparisons with exact arithmetic."""

from fractions import Fraction
from math import comb, isqrt


def regular_return(length, weight):
    if weight % 2:
        return Fraction(0)
    pairs = sum(comb(length, j) * (length - 2*j)**weight
                for j in range(length + 1))
    return Fraction(pairs, 2**length * length**weight)**3


def sparse_weighted_return(n, prime, weight):
    """Return (prime-1)**weight times the probability of a zero sum."""
    q = prime - 1
    support_count = comb(n, 3)
    # A character with j nonzero coordinates has mean -1/q at each
    # intersected position. Scale the row mean by q before taking powers.
    total = Fraction(0)
    for j in range(n + 1):
        scaled = sum((-1)**i * comb(j, i) * comb(n-j, 3-i) * q**(3-i)
                     for i in range(max(0, 3-n+j), min(j, 3) + 1))
        mean = Fraction(scaled, support_count*q**2)
        total += comb(n, j)*q**j * mean**weight
    return total / prime**n


def cutoff(m, weights):
    total = Fraction(0)
    for weight, term in enumerate(weights, 1):
        assert term >= 0
        total += comb(m, weight)*term
        if total > Fraction(1, 2):
            return weight
    return None


def main():
    n, m, prime = 54, 55, 33_554_393
    assert all(prime % d for d in range(2, isqrt(prime) + 1))
    regular = [regular_return(n//3, w) for w in range(1, 7)]
    sparse_p = [sparse_weighted_return(n, prime, w) for w in range(1, 5)]
    sparse_2 = [sparse_weighted_return(n, 2, w) for w in range(1, 5)]
    assert cutoff(m, regular) == 6
    assert cutoff(m, sparse_p) == 4
    assert cutoff(m, sparse_2) is None

    # Independently compare the paper's short proof estimates with the
    # exact probabilities computed using character orthogonality.
    count = comb(n, 3)
    q = prime - 1
    through_three = sum(comb(m, w)*sparse_p[w-1] for w in range(1, 4))
    upper = Fraction(comb(m, 2), count*q)
    upper += Fraction(comb(m, 3), count**2) * (1 + Fraction(6*(n-3), q))
    lower = Fraction(comb(m, 4)*(q-3), count**3)
    assert through_three <= upper < Fraction(1, 2) < lower
    assert lower < comb(m, 4)*sparse_p[3]
    assert sum(comb(m, w)*regular[w-1] for w in range(1, 5)) == Fraction(21367885, 43046721)
    assert sum(comb(m, w)*regular[w-1] for w in range(1, 7)) == Fraction(154953641997605, 183014339639688)
    assert sum(comb(m, w)*sparse_2[w-1] for w in range(1, 5)) == Fraction(16064785, 153809604)
    print('Prime confirmed. Cutoffs: binary regular 6, prime sparse 4, binary sparse at least 5.')


if __name__ == '__main__':
    main()
