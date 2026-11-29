"""Exhaust the binary quotient-sum law for the four lines over F_3."""
from collections import Counter
from itertools import combinations, product


points = list(product(range(3), repeat=2))
forms = [(1, slope) for slope in range(3)] + [(0, 1)]
quotients = [[(a * x + b * y) % 3 for x, y in points] for a, b in forms]


def quotient_sums(a, quotient):
    return tuple(sum(value for value, u in zip(a, quotient) if u == i) % 2
                 for i in range(3))


def times_kernel(a, quotient):
    kernel = [(x, y) for (x, y), u in zip(points, quotient) if u == 0]
    lookup = dict(zip(points, a))
    return tuple(sum(lookup[((x - u) % 3, (y - v) % 3)] for u, v in kernel) % 2
                 for x, y in points)


counts = {pair: [Counter(), Counter()] for pair in combinations(range(4), 2)}
for a in product(range(2), repeat=9):
    total = sum(a) % 2
    quot = [quotient_sums(a, projection) for projection in quotients]
    for i, projection in enumerate(quotients):
        lifted = times_kernel(a, projection)
        assert lifted == tuple(quot[i][u] for u in projection)
        if quot[i] == (total, 0, 0):
            assert projection.count(0) + sum(lifted) <= 6
    for (i, j), by_total in counts.items():
        by_total[total][quot[i], quot[j]] += 1

for by_total in counts.values():
    for total, table in enumerate(by_total):
        vectors = [v for v in product(range(2), repeat=3) if sum(v) % 2 == total]
        assert table == dict.fromkeys(product(vectors, repeat=2), 16)

assert 16**4 < 2 * 15**4
print("512 group-algebra elements, all convolution identities, six quotient pairs "
      "under each total, and the exact entropy comparison checked.")
