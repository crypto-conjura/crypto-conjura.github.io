"""Finite checks for the two-block counting proof. Python 3.10+, no packages.

A record stores an abstract edge's input capacity, output rate, output
capacity and exposure class. We check all three-edge lists, even those
not arising from permutations. No hash function is implemented.
"""

from itertools import product


def require(ok):
    if not ok:
        raise ArithmeticError("check failed")


def repeated_endpoint(records, start):
    seen = set()
    for y, rate, z, _ in records:
        if y != start:
            continue
        if rate in seen:
            return True
        seen.add(rate)
        for v, r, _, _ in records:
            if z == v:
                if r in seen:
                    return True
                seen.add(r)
    return False


def covered(records, start):
    old = [(y, r) for y, r, z, tag in records if tag == "old"]
    second = [z for y, r, z, tag in records if tag == "forward"]
    rates = [r for y, r, z, tag in records if tag == "forward"]
    capacities = second + [start] + [
        y for y, r, z, tag in records if tag == "inverse"]
    if any(start == y for y, r in old):
        return True
    if len(capacities) != len(set(capacities)) or len(rates) != len(set(rates)):
        return True
    if any(y in second and r in rates for y, r in old):
        return True
    reachable = [r for y, r in old if y in second]
    return len(reachable) > len(set(reachable))


def exhaustive():
    checked = 0
    # By symmetry take the salt to be zero.
    for size, count in ((3, 3), (2, 4)):
        s = range(size)
        rows = tuple(product(s, s, s, ("old", "forward", "inverse")))
        for seq in product(rows, repeat=count):
            if repeated_endpoint(seq, 0):
                require(covered(seq, 0))
                checked += 1
    return checked


def weights():
    for t in range(1, 10):
        for c in range(16*t, 32*t+1):
            # Numerator of d(n) with denominator c.
            d = 0
            for n in range(256):
                if n*t <= c:
                    require(n*n*t == n*t + 2*d)
                else:
                    require(8*d >= n*c)
                d += min(c, n*t)
    for m in (2**i for i in range(1, 24)):
        s = t = m**2
        c = m**7
        require(s*t*m**3 == c and s*t**3 == m*c)
        require(s*s*t*t*(m*t)*m**3 == c*c)
        require(s*s*t**4*m**2 == c*c)


if __name__ == "__main__":
    weights()
    print(exhaustive(), "abstract witness cases passed. Weight checks passed.")
