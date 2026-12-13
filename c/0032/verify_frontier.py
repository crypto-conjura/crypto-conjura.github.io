"""Recompute the non-implication coverage of Table 1 of ePrint 2020/596."""

# Direct implications listed in Section 6 of the October 2021 revision.
EDGES = {
    1: (3, 4, 6), 2: (5, 6, 12), 3: (7, 8), 4: (5, 9, 10), 5: (7, 11),
    6: (11,), 7: (13,), 8: (9,), 9: (13,), 10: (11,), 11: (14,),
    12: (13,), 13: (14,), 14: (),
}

UNRESOLVED = {
    2: (9,), 3: (1, 4, 5, 6, 10, 11), 4: (6,), 5: (6, 9), 7: (5, 6, 9, 11),
    8: (1, 3, 4, 5, 6, 7, 10, 11), 9: (4, 5, 6, 7, 10, 11), 10: (6,), 11: (6,),
    12: (2, 5, 6, 7, 9, 11), 13: (5, 6, 7, 9, 11),
}


def main():
    reach = {source: {source, *targets} for source, targets in EDGES.items()}
    for pivot in EDGES:
        for source in EDGES:
            if pivot in reach[source]:
                reach[source] |= reach[pivot]

    cells = {(source, target) for source, targets in UNRESOLVED.items()
             for target in targets}
    assert len(cells) == 41 and all(target not in reach[source] for source, target in cells)
    consequences = {(a, b): {(c, d) for c, d in cells if c in reach[a] and b in reach[d]}
                    for a, b in cells}
    required = sorted(cell for cell in cells
                      if all(cell == h or cell not in covered
                             for h, covered in consequences.items()))
    assert required == [(2, 9), (3, 11), (4, 6), (8, 7), (12, 7), (12, 11)]
    assert set.union(*(consequences[h] for h in required)) == cells

    rows = []
    for h in required:
        covered_by_others = set.union(*(consequences[k] for k in required if k != h))
        rows.append((len(consequences[h]), len(consequences[h] - covered_by_others)))
    assert rows == [(5, 5), (23, 13), (7, 4), (10, 3), (5, 1), (7, 2)]
    assert all(len(covered) < 23 for h, covered in consequences.items() if h != (3, 11))
    print('Verified all 41 open cells and the unique minimum set of six non-implications.')
    print('P3 ⇏ P11 has the largest individual coverage, 23 cells, with 13 exclusive.')


if __name__ == '__main__':
    main()
