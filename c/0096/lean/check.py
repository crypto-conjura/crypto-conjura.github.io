"""Exhaustively verify the explicit 27-symbol four-position code."""
from itertools import combinations, product

SEATS = range(4)
SMALL = tuple((a, (a+s) % 3, (a+2*s) % 3) for a, s in product(range(3), range(2)))
SYMBOLS = tuple(product(range(3), repeat=3))
SLOTS = tuple(tuple(i for i in SEATS if i != r) for r in SEATS)


def encode(parts):
    return tuple(tuple(parts[r][SLOTS[r].index(i)] for r in SEATS if r != i) for i in SEATS)


def views(code, seats):
    return {tuple(word[i] for i in seats) for word in code}


def main():
    code = {encode(parts) for parts in product(SMALL, repeat=4)}
    assert len(SYMBOLS) == 27
    assert len(code) == 1296 and len(code) > len(SYMBOLS)**2
    projections = {ij: views(code, ij) for ij in combinations(SEATS, 2)}
    counts = []
    for size in range(5):
        for seats in combinations(SEATS, size):
            target = views(code, seats)
            edges = [(u, v, projections[i,j])
                     for (u,i),(v,j) in combinations(enumerate(seats),2)]
            consistent = {w for w in product(SYMBOLS, repeat=size)
                          if all((w[u],w[v]) in allowed for u,v,allowed in edges)}
            assert consistent == target
            if size == 3:
                assert len(target) == len(code)
        counts.append(len(SYMBOLS)**size)
    baseline = encode([SMALL[0]]*4)
    change = encode([SMALL[1]]+[SMALL[0]]*3)
    assert sum(x != y for x,y in zip(baseline,change)) == 2
    print("Verified 1296 codewords, alphabet size 27 and minimum distance 2.")
    print("Verified exact pairwise-consistency extension on every coordinate subset.")


if __name__ == "__main__":
    main()
