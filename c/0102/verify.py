"""Check exact views of the three-party vector XOR protocol."""

from collections import Counter
from itertools import product


def check(width):
    size = 1 << width
    reference = {}
    for inputs in product(range(size), repeat=3):
        x, y, z = inputs
        output = x ^ y ^ z
        views = [Counter() for _ in range(8)]
        for pad in range(size):
            u = x ^ pad
            w = u ^ y
            v = w ^ z
            assert v ^ pad == output
            local = ((pad, u, v), (u, w), (w, v))
            for mask in range(8):
                seen = tuple(local[i] for i in range(3) if mask & 1 << i)
                views[mask][seen] += 1
        for mask, distribution in enumerate(views):
            known = tuple(inputs[i] for i in range(3) if mask & 1 << i)
            key = mask, known, output
            assert reference.setdefault(key, distribution) == distribution
    return size**4


if __name__ == "__main__":
    total = sum(check(width) for width in (1, 2, 3))
    print(f"Vector XOR checked on {total:,} input-and-pad assignments and all coalitions.")
