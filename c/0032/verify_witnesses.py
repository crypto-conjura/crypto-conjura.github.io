"""Small exact algebra checks for the four IND-CPA witnesses. Python 3.10+.

These check identities, not asymptotic security or the PRF reductions.
No external dependencies or randomness.
"""
from collections import Counter
from itertools import permutations, product


def bit(a, b):
    return (a & b).bit_count() % 2


def walsh(a, b):
    return 1 - 2 * bit(a, b)


def apply(cols, x):
    y = 0
    for i, col in enumerate(cols):
        if (x >> i) & 1:
            y ^= col
    return y


def suffix():
    # Uniform affine map from two bits to three bits, without a rank condition.
    maps = list(product(range(8), repeat=3))
    for x, xp in permutations(range(4), 2):
        images = Counter((apply(cols, x) ^ g, apply(cols, xp) ^ g)
                         for *cols, g in maps)
        assert len(images) == 64 and set(images.values()) == {8}
    # Fourier character of a translated linear bit.
    for k, shift, w in product(range(4), range(2), range(4)):
        total = sum(walsh(k, x) * (-1)**shift * walsh(w, x) for x in range(4))
        assert total == 4 * (-1)**shift * (k == w)


def rows():
    # Each matrix entry at two distinct nonces is uniform conditional on the key bit.
    for r, s in permutations(range(4), 2):
        for k in range(2):
            images = Counter(tuple(u ^ bit(v, t) ^ (k * (t == 3)) for t in (r, s))
                             for u, v in product(range(2), range(4)))
            assert images == Counter({(0, 0): 2, (1, 0): 2, (0, 1): 2, (1, 1): 2})
    # Two nonce bits, two y bits, two z bits.
    rs = [y | z << 2 | ((r & 1)*z) << 4 | ((r >> 1)*z) << 6 |
          ((r == 3)*(z & 1)) << 8
          for r, y, z in product(range(4), repeat=3)]
    assert min(sum(bit(mask, row) for row in rs) for mask in range(1, 512)) == len(rs)//8
    # Full amplitude sum for a two-bit input with two linear outputs.
    for B, A in product(product(range(4), repeat=2), repeat=2):
        for y, z in product(range(4), repeat=2):
            label = sum((bit(y, B[i]) ^ bit(z, A[i])) << i for i in range(2))
            for w in range(4):
                total = sum(walsh(w, x)*walsh(y, apply(B, x))*walsh(z, apply(A, x))
                            for x in range(4))
                assert total == 4 * (w == label)


def mul(a, b):
    # GF(16) in the basis 1,X,X²,X³ with X⁴+X+1=0.
    result = 0
    while b:
        if b & 1:
            result ^= a
        a = (a << 1) ^ (0b10011 if a & 8 else 0)
        b >>= 1
    return result


def trace(x):
    y = 0
    for _ in range(4):
        y ^= x
        x = mul(x, x)
    assert y in (0, 1)
    return y


def restriction():
    L = [sum(trace(mul(a, 1 << i)) << i for i in range(3)) for a in range(16)]
    assert Counter(L) == Counter({w: 2 for w in range(8)})
    for x, xp in permutations(range(8), 2):
        images = {(mul(a, x) ^ b, mul(a, xp) ^ b)
                  for a, b in product(range(1, 16), range(16))}
        assert images == set(permutations(range(16), 2))
    for a, ap in product(range(1, 16), repeat=2):
        count = sum(L[mul(a, u) ^ mul(ap, v)] == L[mul(a, v) ^ mul(ap, u)] == 0
                    for u, v in product(range(16), repeat=2))
        assert count == (32 if a == ap else 4)


def restricted_bases():
    # Enumerate A^(-T) in dimension three. Its first column lies in S.
    bases = []
    for cols in product(range(8), repeat=3):
        images = [apply(cols, x) for x in range(8)]
        if len(set(images)) == 8:
            bases.append(images)
    assert len(bases) == 168
    for S in ({1, 5}, {3, 7}, {1, 3, 5, 7}):
        restricted = [b for b in bases if b[1] in S]
        for y in range(1, 8):
            counts = Counter(b.index(y) for b in restricted)
            assert counts[1] * len(S) == len(restricted) * (y in S)
            assert len({counts[j] for j in range(2, 8)}) == 1
    for y, yp in product(range(8), repeat=2):
        assert sum(walsh(y, b)*walsh(yp, b) for b in range(8)) == 8*(y == yp)
    # A uniformly permuted character on two bits.
    weights = [sum(sum(walsh(1, p[x])*walsh(y, x) for x in range(4))**2
                   for p in permutations(range(4))) for y in range(4)]
    assert weights == [0, 128, 128, 128]


if __name__ == "__main__":
    for check in (suffix, rows, restriction, restricted_bases):
        check()
        print(check.__name__, "OK")
