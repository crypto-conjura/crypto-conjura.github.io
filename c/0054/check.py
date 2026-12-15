"""Finite checks for the support argument. These tables are not secure PKE."""
from itertools import product
from fractions import Fraction

bits = (0, 1)


def ct(table, pk, bit, coin):
    return table[pk][2*bit+coin]


def dec(table, pk, c):
    options = {m for m, r in product(bits, repeat=2)
               if ct(table, pk, m, r) == c}
    return next(iter(options)) if len(options) == 1 else None


def support_check():
    # Four different auxiliary tapes per public key. Two coins per bit.
    # Enumerate all maps {public key, message, coin} -> 3 symbols.
    valid = invalid = same_tag = repeated_opening = 0
    for table in product(product(range(3), repeat=4), repeat=2):
        ok = all(dec(table, p, ct(table, p, s, w)) == s
                 for p, s, w in product(bits, repeat=3))
        # Secret keys are (s, tag). Hidden auxiliary tapes and opening
        # randomness do not appear in this set.
        keys = set()
        openings = set()
        for s, u, w in product(bits, range(8), bits):
            p = u // 4
            tag = (p, ct(table, p, s, w))
            keys.add((s, tag))
            openings.add((s, tag, u, w))
        tags = {tag for _, tag in keys}
        assert (len(tags) == len(keys)) == ok
        if ok:
            valid += 1
            assert len(tags) < len(openings)
            repeated_opening += 1
            # Keeping arbitrary parsed pairs as the domain loses injectivity.
            assert len(set(product(bits, tags))) > len(tags)
            same_tag += len(keys)
        else:
            invalid += 1
    assert valid + invalid == 3**8
    return valid, invalid, same_tag, repeated_opening


def views():
    # A deliberately redundant tape. Different seeds and different
    # secrets generate each public key. A toy ciphertext exposes its bit.
    def gen(tape):
        return tape % 2, (tape // 2) % 2

    def enc(p, x, w):
        return tuple((p ^ m, w) for m in x)

    def dec_vec(sk, data):
        _, p = sk
        return tuple(a ^ p for a, _ in data)

    count = 0
    for ra, rb, ru, w, h, k in product(range(8), range(8), range(8),
                                        bits, bits, bits):
        s, p = gen(ra)
        t, q = gen(rb)
        _, u = gen(ru)
        # Include the public key in each secret here to implement perfect
        # decryption even with key collisions in this toy example.
        sa, sb = (s, p), (t, q)
        z = (u,)+tuple(a for pair in enc(u, sb, w) for a in pair)
        sk, pub = (sb, z), (q, z)
        assert enc(q, sk[1], h) == enc(pub[0], pub[1], h)
        for msg in [sa, (0, 0)]:
            actual = (p, pub, enc(p, sk[1], h), enc(q, msg, k))
            last = enc(pub[0], msg, k)
            simulated = (p, pub, enc(p, pub[1], h), last)
            assert actual == simulated
            assert dec_vec(sa, actual[2]) == z
            assert dec_vec(sk[0], last) == msg
            count += 1
    return count


def calibration():
    # All signed score tables for three setup outcomes and three fresh
    # trial outcomes. Compare the local-real product to exact-key mass.
    n = cancelled = 0
    for table in product((-1, 0, 1), repeat=9):
        rows = [table[i:i+3] for i in range(0, 9, 3)]
        good = sum(row == (1, 1, 1) for row in rows)
        score = Fraction(sum(x*y for row in rows for x in row for y in row), 27)
        assert score == sum(Fraction(sum(row), 3)**2 for row in rows)/3
        assert score >= Fraction(good, 3)
        cancelled += int(good > 0 and sum(table) == 0)
        n += 1
    return n, cancelled


if __name__ == "__main__":
    print("Correct, incorrect, supported pairs, repeated openings:", support_check())
    print("Real and simulated cycle views:", views())
    print("Score tables and cancellations:", calibration())
