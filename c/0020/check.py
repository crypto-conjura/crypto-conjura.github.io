"""Finite checks for the interval schedule and the transcript calculation."""

from collections import Counter, defaultdict
from itertools import product


def windows():
    count = 0
    for e in range(11):
        d = 2**e
        for start in (1, 73, 4096):
            first = max(4 * d, 2 * start)
            for j in range(first, first + 1024):
                k = (j - d) // (2 * d)
                i = d * (2 * k + 1)
                assert start <= i <= j and j <= 2*i
                assert i % d == 0 and i % (2*d) != 0
                count += 1
    print(count, "scheduled stages in their required intervals")


def records():
    # At t = 2^(n^2) the log of a polynomial clock t^a is a*n^2.
    # Use exponent a+1 for the address length, still below the next row.
    count = skipped = 0
    for n, a in product(range(2, 130), range(1, 65)):
        if a + 1 >= n:
            skipped += 1
            continue
        assert n*n <= a*n*n < (a+1)*n*n < n**3
        count += 1
    assert skipped
    print(count, "record stages,", skipped, "early stages skipped")


def transcripts():
    # One private bit per party. Enumerate every binary first message,
    # every reply map, and every pair of private key maps depending on
    # the private bit and the incoming message.
    bits = (0, 1)
    functions = list(product(bits, repeat=4))
    cases = rectangles = zero = 0
    for send, reply, alice, bob in product(product(bits, repeat=2),
                                           functions, functions, functions):
        fibers = defaultdict(dict)
        for a, b in product(bits, repeat=2):
            u = send[a]
            v = reply[2*b + u]
            fibers[u, v][a, b] = (alice[2*a + v], bob[2*b + u])
        correct = guessed = 0
        for fiber in fibers.values():
            left, right = zip(*fiber)
            assert set(fiber) == set(product(set(left), set(right)))
            agree = sum(x == y for x, y in fiber.values())
            hits = max(Counter(y for _, y in fiber.values()).values())
            assert hits >= agree and hits > 0
            correct += agree
            guessed += hits
            rectangles += 1
        assert 2*guessed > correct
        zero += correct == 0
        cases += 1
    assert zero
    print(cases, "protocols,", rectangles, "rectangles,", zero, "zero agreement")


if __name__ == "__main__":
    windows()
    records()
    transcripts()
