"""Check the modular rectangle decoder and its finite-field collision bound."""

from itertools import product


def floor_sum(length, modulus, step, offset):
    """Sum floor((step * i + offset) / modulus) for 0 <= i < length."""
    total = 0
    while True:
        whole_step, step = divmod(step, modulus)
        whole_offset, offset = divmod(offset, modulus)
        total += whole_step * length * (length - 1) // 2 + whole_offset * length
        end = step * length + offset
        if end < modulus:
            return total
        length, offset = divmod(end, modulus)
        modulus, step = step, modulus


def count_pairs(prime, slope, result, bound_x, lo_y, hi_y):
    length = hi_y - lo_y + 1
    shift = slope * lo_y - result
    return (
        floor_sum(length, prime, slope, shift + bound_x)
        - floor_sum(length, prime, slope, shift - bound_x - 1)
    )


def repair_slope(prime, slope, bound_x, bound_y):
    if count_pairs(prime, slope, 0, 2 * bound_x, -2 * bound_y, 2 * bound_y) != 1:
        return (2 * bound_x + 1) % prime
    return slope


def decode(prime, slope, result, bound_x, bound_y):
    """Decode a unique box point for a slope already verified injective."""
    lo, hi = -bound_y, bound_y
    if count_pairs(prime, slope, result, bound_x, lo, hi) == 0:
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        if count_pairs(prime, slope, result, bound_x, lo, mid):
            hi = mid
        else:
            lo = mid + 1
    x = (result - slope * lo + bound_x) % prime - bound_x
    return x, lo


def check_rectangle(prime, bound_x, bound_y):
    box = list(product(range(-bound_x, bound_x + 1), range(-bound_y, bound_y + 1)))
    accepted = {(x, y) for x, y in box if (x - y * y) % prime == 0}
    diffs = (4 * bound_x + 1) * (4 * bound_y + 1) - 1
    accepted_residues = []
    bad_slopes = 0
    for slope in range(prime):
        good = len({(x + slope * y) % prime for x, y in box}) == len(box)
        actual = repair_slope(prime, slope, bound_x, bound_y)
        assert good == (
            count_pairs(prime, slope, 0, 2 * bound_x, -2 * bound_y, 2 * bound_y) == 1
        )
        if not good:
            bad_slopes += 1
        encoded = {(x + actual * y) % prime: (x, y) for x, y in box}
        assert len(encoded) == len(box)
        for value in range(prime):
            assert decode(prime, actual, value, bound_x, bound_y) == encoded.get(value)
        accepted_residues.append((actual, {v for v, pt in encoded.items() if pt in accepted}))
    assert bad_slopes <= diffs < 4 * len(box)

    true_points = {(x % prime, y % prime) for x, y in accepted}
    word_space = 1 << (prime - 1).bit_length()
    for x, y in product(range(prime), repeat=2):
        accepts = [(x + actual * y) % prime in residues
                   for actual, residues in accepted_residues]
        if (x, y) in true_points:
            assert all(accepts)
        else:
            assert sum(accepts) <= bad_slopes + len(accepted)
            assert sum(accepts[raw % prime] for raw in range(word_space)) <= (
                2 * (bad_slopes + len(accepted))
            )


def main():
    floor_cases = 0
    for length, modulus, step, offset in product(
        range(8), range(1, 15), range(-8, 15), range(-12, 13)
    ):
        expected = sum((step * i + offset) // modulus for i in range(length))
        assert floor_sum(length, modulus, step, offset) == expected
        floor_cases += 1
    rectangles = 0
    for prime, bound_x, bound_y in product((3, 5, 7, 11, 17, 23, 31, 43), range(5), range(5)):
        if (2 * bound_x + 1) * (2 * bound_y + 1) <= prime:
            check_rectangle(prime, bound_x, bound_y)
            rectangles += 1
    print(f"{floor_cases:,} floor sums and {rectangles} rectangle cases passed exact replay.")


if __name__ == "__main__":
    main()
