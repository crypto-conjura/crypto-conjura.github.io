"""Check which original variable types compatible rank witnesses can cover."""

from collections import Counter

from verify_projections import profile


def possible_witnesses(f):
    full = len(f)-1
    return tuple(j for j in range(1, full)
                 if f[j] < f[full]
                 and all(f[j]-f[j ^ (1 << i)] < f[1 << i]
                         for i in range(full.bit_length()) if j >> i & 1))


def slack(f, a, b):
    return f[a] + f[b] - f[a | b] - f[a & b]


def covers(f, candidates, threshold):
    adjacent = {a: {b for b in candidates if a != b and slack(f, a, b) <= threshold}
                for a in candidates}
    counts = Counter()

    def visit(remaining, size, union):
        counts[size, union.bit_count()] += 1
        for a in sorted(remaining):
            remaining.remove(a)
            visit(remaining & adjacent[a], size+1, union | a)

    visit(set(candidates), 0, 0)
    return counts


def main():
    f = [profile(mask) for mask in range(256)]
    assert f[255] == 267
    candidates = possible_witnesses(f)
    assert len(candidates) == 28
    counts = covers(f, candidates, 16)
    assert sum(counts.values()) == 687
    assert max(types for _, types in counts) == 7
    # The simple pairwise test ceases to force proper union at 17.
    assert sum(count for (_, types), count in covers(f, candidates, 17).items()
               if types == 8) == 28
    print("All 687 compatible witness families at slack at most 16 omit an original type.")


if __name__ == "__main__":
    main()
