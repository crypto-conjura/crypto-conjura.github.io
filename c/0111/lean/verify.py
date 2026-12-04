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


def add_sample_slack(total, scale):
    a, b, c, d, e, t = 64, 32, 4, 16, SECRET, 11
    for left, right, given, weight in [
        (a, d, t, 1), (a, c, t, 3), (b, e, c | t, 3),
        (a, d, c | e | t, 3), (b, d, a | t, 6),
        (b, a, d | t, 10), (a, b, t, -4),
    ]:
        add_cmi(total, left, right, given, scale * weight)


def finite_alphabet_certificate():
    total = Counter()
    add_entropy(total, 255, 165)
    add_entropy(total, 254, -165)
    add_sample_slack(total, 33)
    for a, b, given, weight in [
        (2, 1, 212, 66), (2, 1, 208, 66), (2, 1, 200, 66),
        (2, 1, 176, 33), (2, 1, 128, 66), (2, 1, 100, 99),
        (4, 1, 250, 33), (4, 1, 160, 66), (4, 1, 128, 99),
        (8, 1, 246, 132), (8, 1, 132, 99),
    ]:
        add_cmi(total, a, b, given, weight)

    expected = Counter({1: 165, SECRET: -264})
    add_cmi(expected, 32, 16, 64 | 11, 231)
    add_cmi(expected, 32, 64, 16 | 11, 231)
    total.subtract(expected)
    if any(total.values()):
        raise ValueError("The finite-alphabet certificate does not expand to (1).")
    print("Verified 231 (alpha + beta) + 5 gap >= 14 H(S).")


def conditional_matrix_certificate():
    # Base and slope of the doubled Shannon remainder for m >= 4.
    terms = [
        (2, 224, 8, 3), (2, 212, 8, 2), (2, 200, 8, 2), (2, 192, 8, 3),
        (2, 144, 12, 3), (2, 100, 4, 1), (4, 250, 4, 1), (4, 200, 4, 1),
        (4, 128, 8, 3), (4, 98, 8, 3), (8, 246, 16, 5), (8, 128, 12, 3),
    ]
    a, b, c, d, e, t = 64, 32, 4, 16, SECRET, 11
    # All reduced coefficients are polynomials of degree at most two in m.
    for m in (4, 5, 6):
        total = Counter()
        add_entropy(total, 255, 20 + 6 * (m - 4))
        add_entropy(total, 254, -(20 + 6 * (m - 4)))
        for x, given, start, slope in terms:
            add_cmi(total, x, 1, given, start + (m - 4) * slope)
        for left, right, given, weight in [
            (a, d, t, 4), (a, c, t, 4 * (m - 1)), (b, e, c | t, 4 * (m - 1)),
            (a, d, c | e | t, 4 * (m - 1)), (b, d, a | t, 2 * m * (m - 1)),
            (b, a, d | t, 2 * m * (m + 1)), (a, b, t, -4 * m),
        ]:
            add_cmi(total, left, right, given, weight)
        expected = Counter({1: 2 * (3 * m - 2), SECRET: -2 * (5 * m - 4)})
        add_cmi(expected, b, d, a | t, m * (2 * m - 1))
        add_cmi(expected, b, a, d | t, m * (2 * m - 1))
        total.subtract(expected)
        if any(total.values()):
            raise ValueError(f"The conditional-matrix certificate fails at m = {m}.")
    print("Verified the polynomial coefficient identity for every sample count m >= 4.")


def common_information_certificate():
    total = Counter()
    add_entropy(total, 255, 5)
    add_entropy(total, 191, -5)
    for a, b, given, weight in [
        (2, 1, 212, 1), (2, 1, 200, 1), (2, 1, 196, 1), (2, 1, 160, 4),
        (2, 1, 100, 3), (4, 1, 250, 1), (4, 1, 248, 1), (4, 1, 162, 1),
        (4, 1, 128, 5), (8, 1, 246, 4), (8, 1, 224, 1), (8, 1, 196, 1),
        (8, 1, 132, 1), (8, 1, 112, 1),
    ]:
        add_cmi(total, a, b, given, weight)

    a, b, c, d, t = 64, 32, 4, 16, 11
    expected = Counter({1: 5, SECRET: -8})
    add_cmi(expected, a, b, t, 2)
    add_cmi(expected, a, b, d | t, -2)
    add_cmi(expected, a, c, t, -2)
    add_cmi(expected, b, SECRET, c | t, -2)
    add_cmi(expected, a, d, c | SECRET | t, -2)
    total.subtract(expected)
    if any(total.values()):
        raise ValueError("The common-information certificate does not expand to its claimed bound.")
    print("Verified 5 mean share + 2 mean recovery-share deficit >= 8 H(S).")


def joint_recovery_certificate():
    total = Counter()
    add_entropy(total, 255, 103)
    add_entropy(total, 254, -103)
    add_sample_slack(total, 1)
    for a, b, given, weight in [
        (4, 8, 3, 43), (32, 64, 21, 16), (16, 32, 9, 16), (2, 4, 1, 87),
        (4, 8, 1, 16), (4, 8, 19, 16), (16, 64, 175, 22), (1, 4, 0, 103),
        (4, 16, 11, 21), (8, 64, 183, 81), (4, 32, 3, 44), (4, 64, 11, 50),
    ]:
        add_cmi(total, a, b, given, weight)

    a, b, c, d, t = 64, 32, 4, 16, 11
    # Add 28(q - F) and keep the 28 units of the auxiliary penalty separate.
    add_cmi(total, a, b, t, -28)
    add_cmi(total, a, b, d | t, 28)
    add_cmi(total, a, c, t, 28)
    add_cmi(total, b, SECRET, c | t, 28)
    add_cmi(total, a, d, c | SECRET | t, 56)
    if {mask: weight for mask, weight in total.items() if weight} != {1: 103, SECRET: -162}:
        raise ValueError("The joint recovery certificate does not expand to its claimed bound.")
    for start in range(7):
        for sign in (1, -1):
            a, c, d = ((start + sign * i) % 7 for i in (6, 2, 4))
            context = {(start + sign * i) % 7 for i in (0, 1, 3)}
            if (c in {4, 6} and 5 not in context) or (c == 5 and {a, d} & {4, 6}):
                raise ValueError("Unexpected observation in the nonlinear example.")
    print("Verified 103 mean share + 28 mean joint-view penalty >= 162 H(S).")


def residual_dependence_certificate():
    a, b, c, d, t = 64, 32, 4, 16, 11
    # Each row lists its two arguments, conditioning mask, and weights
    # for p = 1 and p = 2, respectively.
    rows = [
        (2, 1, 212, 2, 0), (2, 1, 208, 4, 8), (2, 1, 200, 2, 0),
        (2, 1, 160, 6, 8), (2, 1, 112, 4, 8), (2, 1, 100, 2, 0),
        (4, 1, 250, 2, 4), (4, 1, 248, 2, 8), (4, 1, 194, 4, 8),
        (4, 1, 128, 6, 8), (4, 1, 98, 2, 4), (8, 1, 246, 8, 12),
        (8, 1, 160, 4, 8), (8, 1, 128, 4, 8), (8, 1, 70, 0, 4),
    ]
    for p in (1, 2):
        total = Counter()
        add_entropy(total, 255, 6 * p + 4)
        add_entropy(total, 254, -(6 * p + 4))
        for x, y, given, *weights in rows:
            add_cmi(total, x, y, given, weights[p - 1])
        expected = Counter({1: 6 * p + 4, SECRET: -8 * (p + 1)})
        add_cmi(expected, b, a | d, t, -4 * p)
        add_cmi(expected, b, a, t, 4)
        add_cmi(expected, b, d, t, 4)
        for x, y, given in [(a, c, t), (a, d, c | SECRET | t), (b, SECRET, c | t)]:
            add_cmi(expected, x, y, given, -4 * (2 - p))
        total.subtract(expected)
        if any(total.values()):
            raise ValueError(f"The residual dependence certificate fails at p = {p}.")
    print("Verified the two Shannon certificates for the residual dependence bound.")


def copy_leakage_certificates():
    a, b, c, d, t = 64, 32, 4, 16, 11
    lower = Counter({1: 33 * 272, SECRET: -50 * 272 - 128})
    upper = Counter({1: 33 * 74, SECRET: -50 * 74 + 136})
    anchor = Counter({1: 33 * 32, SECRET: -50 * 32 + 16})

    add_cmi(lower, b, a | d, t, 1056)
    add_entropy(lower, 255, -264)
    add_entropy(lower, b | c | SECRET | t, 264)
    add_cmi(upper, b, a | d, t, -1056)
    add_cmi(upper, b, a, t, 264)
    add_cmi(upper, b, a, d | t, -264)
    for x, y, given in [(a, c, t), (b, SECRET, c | t), (a, d, c | SECRET | t)]:
        add_cmi(lower, x, y, given, -1056)
        add_cmi(upper, x, y, given, 792)
    for x, given in [(d, a | t), (a, d | t)]:
        add_cmi(lower, b, x, given, -2640)
        add_cmi(upper, b, x, given, 1584)
        add_cmi(anchor, b, x, given, -264)

    # Columns certify the lower and upper four-draw expressions and the
    # upper bound on the sum of the two anchor mutual informations.
    rows = [
        (2, 1, 112, 5016, 0, 264), (2, 1, 128, 5016, 0, 0),
        (2, 1, 160, 264, 1551, 1056), (2, 1, 196, 3960, 0, 264),
        (2, 1, 208, 0, 2013, 0), (2, 1, 212, 528, 0, 0),
        (4, 1, 74, 792, 1551, 0), (4, 1, 98, 2640, 462, 264),
        (4, 1, 128, 3960, 0, 264), (4, 1, 160, 0, 891, 0),
        (4, 1, 194, 0, 0, 792), (4, 1, 224, 3696, 0, 0),
        (4, 1, 248, 3696, 1320, 528), (4, 1, 250, 1848, 660, 264),
        (8, 1, 112, 0, 429, 528), (8, 1, 128, 0, 2442, 792),
        (8, 1, 132, 5016, 0, 0), (8, 1, 192, 3696, 0, 0),
        (8, 1, 194, 1320, 429, 0), (8, 1, 246, 6864, 1782, 792),
    ]
    for i, expected in enumerate((lower, upper, anchor)):
        total = Counter()
        weight = (8448, 2442, 1056)[i]
        add_entropy(total, 255, weight)
        add_entropy(total, 254, -weight)
        add_sample_slack(total, (0, 198, 0)[i])
        for x, y, given, *weights in rows:
            if weights[i] < 0:
                raise ValueError("Negative coefficient in the copy leakage certificate.")
            add_cmi(total, x, y, given, weights[i])
        total.subtract(expected)
        if any(total.values()):
            raise ValueError(f"The copy leakage certificate fails in column {i + 1}.")
    print("Verified the three exact coefficient sums for four or more re-deals.")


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

    add_sample_slack(total, 1)
    result = {mask: weight for mask, weight in total.items() if weight}
    if result != {1: 33, SECRET: -50}:
        raise ValueError(f"Unexpected reduced coefficients: {result}")
    print("Weighted entropy inequalities reduce to 33 h(1) - 50 H(S).")
    finite_alphabet_certificate()
    conditional_matrix_certificate()
    common_information_certificate()
    joint_recovery_certificate()
    residual_dependence_certificate()
    copy_leakage_certificates()


if __name__ == "__main__":
    main()
