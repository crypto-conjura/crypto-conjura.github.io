"""Small exact checks for the finite counting steps in the oracle note."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, prod


def tables():
    # Two-bit input. Labels of distinct pairs are sampled without replacement.
    for a in (1, 2, 3):
        for u, v in permutations(range(4), 2):
            yield a, tuple(u if x in (0, a) else v for x in range(4))


def run(pair, sigma, decisions, counts=None):
    # Actions can depend on all earlier observable replies. The enriched
    # transcript additionally records equality even on an answer of zero.
    trace = []
    seen = [set(), set()]
    guessed = [set(), set()]
    cache = {}
    y = 0
    for step in range(9):
        i = ((y >> 1) + step) % 2
        a, f = pair[i]
        if counts is not None and i not in cache:
            excluded = guessed[i] | {u ^ v for u, v in combinations(seen[i], 2)}
            allowed = {1, 2, 3} - excluded
            if a in allowed:
                counts[(tuple(trace), tuple(sorted(allowed)))][a] += 1
            else:
                # An unmarked table must not have produced a collision.
                assert len({f[x] for x in seen[i]}) < len(seen[i])
        if step in (0, 1, 3, 5):
            x = (step + y) % 4
            seen[i].add(x)
            y = f[x]
            trace.append((i, "label", x, y))
        else:
            z = 1 + (step + y) % 3
            guessed[i].add(z)
            if a == z and i not in cache:
                if sigma is not None and len(cache) == len(sigma):
                    return tuple(trace), tuple(cache.values()), False
                cache[i] = decisions[i] if sigma is None else sigma[len(cache)]
            y = cache[i] if a == z else 0
            trace.append((i, "guess", z, a == z, y))
    return tuple(trace), tuple(cache.values()), True


def replay():
    histories = runs = exhausted = 0
    for s in (1, 2):
        for sigma in product(range(2), repeat=s):
            counts = defaultdict(Counter)
            for pair in product(tables(), repeat=2):
                run(pair, sigma, None, counts)
            for (_, allowed), freq in counts.items():
                assert sorted(freq) == list(allowed)
                assert len(set(freq.values())) == 1
                histories += 1
        for pair in product(tables(), repeat=2):
            for bit in (0, 1):
                # The second decision may depend on the first table and bit.
                decisions = (bit, bit ^ (pair[0][0] & 1))
                trace, bits, _ = run(pair, None, decisions)
                sigma = (bits + (0,)*s)[:s]
                prefix, used, finished = run(pair, sigma, None)
                assert prefix == trace[:len(prefix)]
                assert (finished and trace == prefix) or len(used) == s
                exhausted += not finished
                runs += 1
    assert exhausted > 0
    return histories, runs, exhausted


def targets():
    tests = 0
    for n in range(1, 7):
        for s in range(1, n+1):
            for u in range(s, n+1):
                assert F(comb(u, s), comb(n, s)) <= F(u, n)**s
            for masses in product((0, F(1, 2), 1), repeat=n):
                # Per-target success probabilities, sampled without replacement.
                success = F(sum(prod(t) for t in combinations(masses, s)), comb(n, s))
                p = F(sum(masses), n)
                assert max(0, p - F(s-1, n))**s <= success
                tests += 1
    return tests


if __name__ == "__main__":
    print("prefix classes, replays, answer strings exhausted", replay())
    print("distinct-target mass tests", targets())
