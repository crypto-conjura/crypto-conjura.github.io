"""Exact finite checks for one-message audits. No external packages."""
from itertools import product
from math import comb, log2
from collections import Counter
from fractions import Fraction
from random import Random


def rank(rows):
    pivots = {}
    for x in rows:
        while x:
            k = x.bit_length()
            if k not in pivots:
                pivots[k] = x
                break
            x ^= pivots[k]
    return len(pivots)


def linear_messages():
    # Two two-bit keys and two bit-OT pairs. All linear two-bit messages.
    # Condition on the selected bits, then add the keys in chain-rule order.
    # A linear image of independent unbiased bits has entropy equal to rank.
    obs = [sum(1 << (2*j + ((s >> j) & 1)) for j in range(2))
           for s in range(4)]
    count = tight = 0
    for rows in product(range(256), repeat=2):
        def H(mask):
            return rank([r & mask for r in rows])

        conditional = H(15)
        profiles = []
        for seen in obs:
            full, rest, noise = [H(mask ^ seen) for mask in (255, 207, 15)]
            profiles.append((2+rest-full, 2+noise-rest))
        for s in range(4):
            gain = 0
            for bit in (1, 2):
                diff = [a-b for a, b in zip(profiles[s], profiles[s ^ bit])]
                assert max(map(abs, diff)) <= 1
                gain += sum(max(0, d) ** 2 for d in diff)
            assert gain <= conditional
            tight += int(gain == conditional and gain > 0)
        # 16 times total variance <= 8 times communication conditioned on keys.
        var16 = sum(4*sum(t*t for t in v)-sum(v)**2 for v in zip(*profiles))
        assert 2*var16 <= 16*conditional
        count += 1
    return count, tight


def nonlinear():
    # A two-bit message on independent pairs and keys with a private coin.
    # The joint tables are complete for each sampled encoding. Bayes
    # identities use fractions. The log-moment comparison is numerical.
    rng = Random(79)
    samples = checked = 0
    for _ in range(32):
        W = [(x, a, rng.randrange(4)) for x in range(4)
             for a in range(16) for coin in range(2)]
        drops, changes = {}, {}
        for s in range(4):
            seen = sum(1 << (2*j + ((s >> j) & 1)) for j in range(2))
            def counts(mask):
                return [Counter((a & mask, t, x % (1 << i)) for x, a, t in W)
                        for i in range(3)]
            def mass(table, mask, i, w):
                x, a, t = W[w]
                return table[i][a & mask, t, x % (1 << i)]
            prior = counts(seen)
            log_sq = 0
            for j in range(2):
                union = seen | (3 << (2*j))
                joint = counts(union)
                for w in range(len(W)):
                    before = [mass(prior, seen, i, w) for i in range(3)]
                    after = [mass(joint, union, i, w) for i in range(3)]
                    p = [Fraction(b, a) for a, b in zip(before, after)]
                    for i in range(2):
                        ratio = p[i+1]/p[i]
                        drops[w, s, i] = Fraction(before[i], before[i+1])
                        changes[w, s, i, j] = ratio
                        log_sq += log2(ratio)**2
            assert log_sq/len(W) <= 64*2
        for (w, s, i, j), gain in changes.items():
            t = s ^ (1 << j)
            assert drops[w, s, i]/drops[w, t, i] == gain/changes[w, t, i, j]
            checked += 1
        samples += 1
    return samples, checked


def patterns(n=3):
    words = range(1 << n)
    count = 0
    for mask in range(1, 1 << len(words)):
        code = [w for w in words if mask >> w & 1]
        for z in words:
            if z in code:
                continue
            match = {s: [w for w in code if not (w ^ z) & s] for s in words}
            targets = set()
            for s in words:
                if len(match[s]) != 1:
                    continue
                if any(len(match[s & ~(1 << j)]) != 1 for j in range(n)):
                    continue
                mismatches = match[s][0] ^ z
                for j in range(n):
                    if (mismatches >> j) & 1:
                        t = s | (1 << j)
                        assert not match[t] and t not in targets
                targets.add(s | (mismatches & -mismatches))
            for cutoff in range(n+1):
                eligible = [s for s in words if s.bit_count() >= cutoff]
                assert 2*sum(t.bit_count() > cutoff for t in targets) <= len(eligible)
                count += 1
    # Without deletion robustness, each two-bit view of an odd word
    # extends uniquely to even parity. Three of the four high views accept.
    even = [0, 3, 5, 6]
    accepts = [s for s in words if s.bit_count() >= 2
               and sum(not (w ^ 1) & s for w in even) == 1]
    assert accepts == [3, 5, 6]
    return count


def toeplitz(n=5, d=3, pad=2):
    # Enumerate all diagonal seeds, including singular matrices.
    total = 1 << (n+d-1)
    seen = [0] * (1 << n)
    full = seen.copy()
    for seed in range(total):
        G = [(seed >> i) & ((1 << d)-1) for i in range(n)]
        for s in range(1 << n):
            sub = [a for j, a in enumerate(G) if s >> j & 1]
            seen[s] += rank([a & ((1 << pad)-1) for a in sub]) < len(sub)
            full[s] += rank(sub) < d
    for s in range(1 << n):
        assert seen[s] * (1 << pad) <= total * (1 << s.bit_count())
        assert full[s] * (1 << s.bit_count()) <= total * (1 << d)
    return total * (1 << n)


def quantiles():
    count = 0
    for n in range(40, 321, 8):
        mass = [comb(n, i) for i in range(n+1)]
        assert n * max(mass)**2 <= 4**n
        for alpha_den in (2, 8, 32):
            h = n
            high = mass[h]
            while high * alpha_den < 2**n:
                h -= 1
                high += mass[h]
            for k in range(1, n//10):
                d = h-2*k
                if d < 2*k:
                    continue
                exposed = sum(mass[d-2*k+1:])
                assert 0 <= exposed*alpha_den-2**n <= 4*k*max(mass)*alpha_den
                count += 1
    return count


if __name__ == "__main__":
    assert __debug__, "Run without -O"
    print("linear messages and nonzero pointwise equalities", linear_messages())
    print("nonlinear samples and posterior identities", nonlinear())
    print("invalid word and threshold cases", patterns())
    print("Toeplitz matrix and pattern pairs", toeplitz())
    print("binomial quantile cases", quantiles())
