"""Exact finite checks for the completion partition and the query blocks."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product


def completion_checks(n):
    completions = defaultdict(int)
    for i, permutation in enumerate(permutations(range(n))):
        pairs = list(enumerate(permutation))
        for size in range(n + 1):
            for record in combinations(pairs, size):
                completions[record] |= 1 << i
    checks = 0
    for record, parent in completions.items():
        if len(record) == n:
            continue
        for direction in (record, tuple(sorted((y, x) for x, y in record))):
            parent = completions[direction]
            used_x, used_y = {x for x, _ in direction}, {y for _, y in direction}
            for x in set(range(n)) - used_x:
                children = 0
                for y in set(range(n)) - used_y:
                    child = tuple(sorted((*direction, (x, y))))
                    block = completions[child]
                    assert not children & block
                    children |= block
                    assert block.bit_count() * (n - len(direction)) == parent.bit_count()
                assert children == parent
                checks += 1
    return checks


def nonzero(state):
    return {registers: amplitude for registers, amplitude in state.items() if amplitude}


def decompress(state, outputs):
    # Use |blank>/sqrt(m) in place of the normalized blank basis vector.
    # The swap is rational in this basis, where m = |outputs|.
    uniform = Fraction(1, len(outputs))
    result = defaultdict(Fraction)
    for (label, *rest), amplitude in state.items():
        if label is None:
            for target in outputs:
                result[(target, *rest)] += amplitude * uniform
        else:
            result[(label, *rest)] += amplitude
            if label in outputs:
                result[(None, *rest)] += amplitude
                for target in outputs:
                    result[(target, *rest)] -= amplitude * uniform
    return nonzero(result)


def addition_query(state, outputs, add, sanitize=False):
    looked_up = defaultdict(Fraction)
    for (label, answer), amplitude in decompress(state, outputs).items():
        if label is not None:
            looked_up[label, add(answer, label)] += amplitude
        elif not sanitize:
            looked_up[label, answer] += amplitude
    return decompress(looked_up, outputs)


def swap_query(state, outputs):
    looked_up = defaultdict(Fraction)
    for (label, answer, scratch), amplitude in decompress(state, outputs).items():
        if label is not None:
            if scratch is None:
                scratch = label
            elif scratch == label:
                scratch = None
        looked_up[label, answer, scratch] += amplitude
    return decompress(looked_up, outputs)


def via_scratch(state, outputs, add):
    starting = {(label, answer, None): amplitude for (label, answer), amplitude in state.items()}
    computed = swap_query(starting, outputs)
    shifted = {(label, answer if scratch is None else add(answer, scratch), scratch): amplitude
               for (label, answer, scratch), amplitude in computed.items()}
    result = swap_query(shifted, outputs)
    assert all(scratch is None for _, _, scratch in result)
    return {(label, answer): amplitude for (label, answer, _), amplitude in result.items()}


def block_checks(n, add):
    checks = 0
    for size in range(1, n + 1):
        for outputs in combinations(range(n), size):
            for label, answer in product((None, *range(n)), range(n)):
                basis = {(label, answer): Fraction(1)}
                assert decompress(decompress(basis, outputs), outputs) == basis
                assert addition_query(basis, outputs, add) == via_scratch(basis, outputs, add)
                checks += 2
            for answer in range(n):
                harmonic = [{(None, answer): Fraction(1)}]
                harmonic.extend({(outputs[0], answer): Fraction(1), (y, answer): Fraction(-1)}
                                for y in outputs[1:])
                for state in harmonic:
                    assert addition_query(state, outputs, add, sanitize=True) == addition_query(state, outputs, add)
                    checks += 1
    return checks


def main():
    partitions = sum(completion_checks(n) for n in range(2, 6))
    blocks = sum(block_checks(n, lambda a, b: (a + b) % n) for n in range(2, 6))
    blocks += block_checks(4, lambda a, b: a ^ b)
    print(f"Checked {partitions:,} completion partitions and {blocks:,} exact block identities.")


if __name__ == "__main__":
    main()
