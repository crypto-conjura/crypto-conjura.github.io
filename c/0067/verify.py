"""Replay exact sampling and cancellation estimates for the proof."""

from fractions import Fraction
from functools import cache
from itertools import product
from math import comb


@cache
def matching_pairs(zeros, ones, count):
    if not count:
        return Fraction(1)
    ways = comb(zeros+ones, 2)
    success = Fraction(0)
    for used_zero, used_one in ((2, 0), (0, 2)):
        placements = comb(zeros, used_zero)*comb(ones, used_one)
        if placements:
            success += Fraction(placements, ways)*matching_pairs(
                zeros-used_zero, ones-used_one, count-1)
    return success


def amplitude(zeros, nonzeros, count, q):
    return sum((Fraction(comb(nonzeros, k)*comb(zeros, count-k),
                         comb(zeros+nonzeros, count)*(q-1)**k)
                for k in range(count+1)), Fraction(0))


def main():
    cancellation_cases = 0
    for count in range(1, 6):
        for bits in product(range(2), repeat=2*count):
            total = sum((-1)**sum(bits[2*i+swap] for i, swap in enumerate(swaps))
                        for swaps in product(range(2), repeat=count))
            if any(bits[2*i] != bits[2*i+1] for i in range(count)):
                assert total == 0
            else:
                assert abs(total) == 2**count
            cancellation_cases += 1
    pair_cases = coefficient_cases = 0
    for m in range(32, 129, 4):
        for count in range(1, m//32 + 1):
            cap = Fraction(15,16)**count
            for ones in range(m//4, 3*m//4 + 1):
                assert matching_pairs(m-ones, ones, count) <= cap
                pair_cases += 1
            for nonzero in range(m//4, m+1):
                for q in (3, 4, 5, 7, 8, 9, 16):
                    assert amplitude(m-nonzero, nonzero, count, q) <= cap
                    coefficient_cases += 1
    assert Fraction(15,16)**16 <= Fraction(1,2)
    print(f"{cancellation_cases:,} exact swap checks, {pair_cases:,} pair samples, "
          f"and {coefficient_cases:,} nonbinary moment checks passed.")


if __name__ == "__main__":
    main()
