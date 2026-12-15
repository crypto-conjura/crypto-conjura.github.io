"""Small exact checks accompanying c/0019. No asymptotic claims follow."""

from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import comb


def certificates():
    """Two adaptive probes on four bits. Weight one tape eight times."""
    rows = list(product(range(2), repeat=4))
    # Each tape chooses a first address and the next address for each bit.
    trees = [(i, (j, k)) for i in range(4) for j, k in
             ((i, i), ((i + 1) % 4, (i + 2) % 4))]
    traces = {}
    for tree, row in product(trees, rows):
        i, branch = tree
        j = branch[row[i]]
        traces[tree, row] = (row[j], {i, j})
    stable = unstable = changed = 0
    for core, extras in product(trees, combinations_with_replacement(trees, 3)):
        tapes = (core,) * 8 + extras
        modes, marks = {}, {}
        for a in rows:
            ones = sum(traces[t, a][0] for t in tapes)
            if 4 * max(ones, len(tapes) - ones) <= 3 * len(tapes):
                unstable += 1
                break
            modes[a] = 2 * ones > len(tapes)
            counts = Counter(i for t in tapes for i in traces[t, a][1])
            marks[a] = {i for i in counts if 8 * counts[i] >= len(tapes)}
            assert len(marks[a]) <= 16
        else:
            stable += 1
            for a, b in product(rows, repeat=2):
                if all(a[i] == b[i] for i in marks[a]):
                    assert modes[a] == modes[b]
                    changed += a != b
    assert stable and unstable and changed
    print(stable, "stable mixtures,", unstable, "unstable,", changed, "changes")


def trials():
    """All four-input maps into six strings, including two long outputs."""
    values = ("", "0", "1", "101", "1010", "10101")
    count = 0
    for f in product(values, repeat=4):
        g = tuple((v + "#")[:4].split("#")[0] if len(v) < 4 else None
                  for v in f)
        # One protected seed out of 32. The other seeds use a representative.
        hits = passes = 0
        for x, r in product(range(4), range(32)):
            y = f[x]
            if len(y) >= 4:
                guess = next(i for i in range(4) if f[i] == y)
            else:
                guess = 0 if r == 0 else g.index(y)
            hits += f[guess] == y
            passes += g[x] is not None and g[guess] != g[x]
        assert hits + passes == 128 and 32 * passes <= 128
        count += 1
    print(count, "maps with exact inversion / trial complement")


def shared_table():
    """With memory, average inversion over all maps against every fixed guess."""
    maps = list(product(range(4), repeat=4))
    for guess in maps:
        hits = sum(f[guess[y]] == y for f in maps for y in f)
        # Either the actual input is guessed, or a second input matches.
        assert Fraction(hits, 4 * len(maps)) == Fraction(1, 4) + Fraction(3, 16)
    print(len(maps)**2, "shared map / guess pairs")


def amplification():
    for n in range(2, 5):
        k = 32 * 4**n
        assert Fraction(k - 1, k) ** (4 * k) < Fraction(1, 16)
    for m in range(4, 101):
        bad = sum(comb(m, i) * 15**(m - i) for i in range((m + 1)//2, m + 1))
        assert bad * 2**m <= 16**m
    print("agreement and majority tails checked")


if __name__ == "__main__":
    certificates()
    trials()
    shared_table()
    amplification()
