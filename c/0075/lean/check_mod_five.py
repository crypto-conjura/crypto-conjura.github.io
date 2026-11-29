"""Independent integer checks of the five-symbol construction."""

import argparse
from itertools import combinations, product


def bit(row):
    return int(sum(value * value for value in row) % 5 in (0, 1))


def check_residues():
    for required, visible in product(range(5), repeat=2):
        count = sum(
            (visible + a * a + (required - a) ** 2) % 5 in (0, 1)
            for a in range(5)
        )
        assert 1 <= count <= 4, (required, visible, count)
    print("All 25 pairs of visible square sum and required missing sum pass.")


def check_tables(n):
    tables = [[], []]
    for prefix in product(range(5), repeat=n - 1):
        row = (*prefix, -sum(prefix) % 5)
        tables[bit(row)].append(row)

    for size in (n - 2, n - 1):
        for coalition in combinations(range(n), size):
            zero, one = (
                {tuple(row[i] for i in coalition) for row in table}
                for table in tables
            )
            if size == n - 2:
                assert zero == one and len(zero) == 5**size, (n, coalition)
            else:
                assert zero.isdisjoint(one), (n, coalition)
                assert len(zero | one) == 5**size, (n, coalition)
    print(f"n={n}: {len(tables[0])} zero rows, {len(tables[1])} one rows. All boundary coalitions pass.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-n", type=int, default=7)
    args = parser.parse_args()
    if args.max_n < 2:
        parser.error("--max-n must be at least 2")
    check_residues()
    for n in range(2, args.max_n + 1):
        check_tables(n)


if __name__ == "__main__":
    main()
