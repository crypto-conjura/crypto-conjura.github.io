"""Check reused-key symmetry, small marginals, and the repeat tail exactly."""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb


def pattern(symbols):
    blocks = {}
    return tuple(blocks.setdefault(symbol, len(blocks)) for symbol in symbols)


def histogram(array, samples):
    return tuple(sorted(pattern(array[i:i+samples]) for i in range(0, len(array), samples)))


def repeats(hist, samples):
    return sum(samples - len(set(blocks)) for blocks in hist)


def assignments(q, code, samples):
    n = len(code[0])
    alphabet = list(permutations(range(q)))
    counts = Counter()
    for index in permutations(range(n)):
        for labels in product(alphabet, repeat=n):
            for rows in product(code, repeat=samples):
                counts[tuple(labels[i][row[index[i]]] for i in range(n) for row in rows)] += 1
    return counts


def add_noise(raw, q, coordinates):
    # Substitution probability is 1/2. The transition numerator is q+1
    # for an unchanged symbol and 1 for any other symbol, over 2q.
    current = raw
    for i in range(coordinates):
        result = Counter()
        for word, count in current.items():
            for value in range(q):
                target = (*word[:i], value, *word[i+1:])
                result[target] += count * (1+q if word[i] == value else 1)
        current = result
    assert sum(current.values()) == sum(raw.values()) * (2*q)**coordinates
    return current


def check_case(q, code, samples, distance):
    n = len(code[0])
    cells = n*samples
    case_checks = 0
    raw = assignments(q, code, samples)
    noisy = add_noise(raw, q, cells)
    arrays = list(product(range(q), repeat=cells))
    histograms = {word: histogram(word, samples) for word in arrays}
    for distribution in (raw, noisy, Counter(dict.fromkeys(arrays, 1))):
        hist_weight = {}
        for word, hist in histograms.items():
            weight = distribution[word]
            assert hist_weight.setdefault(hist, weight) == weight
        case_checks += len(histograms)
        mass = sum(distribution.values())
        for size in range(1, min(2*distance-1, cells)+1):
            for selected in combinations(range(cells), size):
                marginal = defaultdict(int)
                for word, count in distribution.items():
                    marginal[tuple(word[i] for i in selected)] += count
                assert len(marginal) == q**size
                assert all(q**size * count == mass for count in marginal.values())
                case_checks += 1
        for limit in range(1, distance):
            heavy = sum(count for word, count in distribution.items()
                        if repeats(histograms[word], samples) >= limit)
            assert heavy * q**limit <= mass * comb(n*comb(samples, 2), limit)
            case_checks += 1
    return case_checks


def encode(hist):
    edges = []
    for blocks in hist:
        roots = {}
        first = True
        for sample, block in enumerate(blocks):
            if block in roots:
                edges.append((roots[block], sample, first))
                first = False
            else:
                roots[block] = sample
    return tuple(edges)


def histogram_checks():
    count = 0
    for samples in range(2, 5):
        patterns = sorted({pattern(word) for word in product(range(samples), repeat=samples)})
        for columns in range(5):
            encoded = set()
            for hist in combinations_with_replacement(patterns, columns):
                code = encode(hist)
                assert len(code) == repeats(hist, samples)
                assert code not in encoded
                encoded.add(code)
            count += len(encoded)
    return count


if __name__ == "__main__":
    binary_even = [((a ^ b), a, b) for a, b in product(range(2), repeat=2)]
    ternary_even = [((a+b) % 3, a, b) for a, b in product(range(3), repeat=2)]
    checks = check_case(2, binary_even, 3, 3)
    checks += check_case(3, [(a, a) for a in range(3)], 3, 2)
    checks += check_case(3, ternary_even, 2, 3)
    encodings = histogram_checks()
    print(f"Checked {checks:,} distribution identities and {encodings:,} distinct histogram encodings.")
