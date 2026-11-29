"""Expand the proof note's entropy certificate using exact integer coefficients."""
from collections import Counter

SECRET = 128
PARTIES = 127


def orbit(mask):
    """Least mask among the rotations and reflections of the seven seats."""
    seats = [i for i in range(7) if mask & (1 << i)]
    return min(sum(1 << ((k + sign * i) % 7) for i in seats)
               for k in range(7) for sign in (1, -1))


def qualified(mask):
    return any(all(mask & (1 << ((k + j) % 7)) for j in range(5))
               for k in range(7))


def add_entropy(total, mask, weight):
    seats = mask & PARTIES
    if seats:
        total[orbit(seats)] += weight
    if mask & SECRET and not qualified(seats):
        total[SECRET] += weight


def add_cmi(total, a, b, given, weight):
    """Add weight times I(a;b | given)."""
    add_entropy(total, a | given, weight)
    add_entropy(total, b | given, weight)
    add_entropy(total, a | b | given, -weight)
    add_entropy(total, given, -weight)


def main():
    total = Counter()
    add_entropy(total, 255, 33)
    add_entropy(total, 254, -33)
    for a, given, weight in [
        (2, 0, 17), (2, 8, 2), (2, 12, 17), (2, 20, 16), (2, 84, 2),
        (4, 2, 17), (4, 16, 14), (4, 26, 9), (4, 248, 14), (4, 250, 8),
        (8, 0, 16), (8, 22, 22), (8, 246, 25),
    ]:
        add_cmi(total, a, 1, given, weight)

    a, b, c, d, e, t = 64, 32, 4, 16, SECRET, 11
    for left, right, given, weight in [
        (a, d, t, 1), (a, c, t, 3), (b, e, c | t, 3),
        (a, d, c | e | t, 3), (b, d, a | t, 6),
        (b, a, d | t, 10), (a, b, t, -4),
    ]:
        add_cmi(total, left, right, given, weight)
    result = {mask: weight for mask, weight in total.items() if weight}
    if result != {1: 33, SECRET: -50}:
        raise ValueError(f"Unexpected reduced coefficients: {result}")
    print("Weighted entropy inequalities reduce to 33 h(1) - 50 H(S).")


if __name__ == "__main__":
    main()
