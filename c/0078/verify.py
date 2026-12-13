"""Check the division-free PIR over small fields, including characteristics 2 and 3."""

from itertools import product
from random import Random


class QuadraticRing:
    """Pairs represent a + b*T, with T*T = T + 1."""

    def __init__(self, prime):
        self.p = prime
        self.zero = (0, 0)
        self.one = (1, 0)
        self.t = (0, 1)

    def reduce(self, pair):
        return tuple(x % self.p for x in pair)

    def add(self, x, y):
        a, b = x
        c, d = y
        return self.reduce((a + c, b + d))

    def mul(self, x, y):
        a, b = x
        c, d = y
        return self.reduce((a * c + b * d, a * d + b * c + b * d))

    def dot(self, xs, ys):
        result = self.zero
        for x, y in zip(xs, ys):
            result = self.add(result, self.mul(x, y))
        return result


def query(ring, point, mask, multiplier, m):
    return tuple(
        tuple(ring.add((int(j == point[axis]), 0), ring.mul(multiplier, mask[axis][j]))
              for j in range(m))
        for axis in range(3)
    )


def gradients(ring, database, q, m):
    # Reply has three blocks of m elements, with no value of the cubic.
    grad = [[ring.zero for _ in range(m)] for _ in range(3)]
    for ix, value in zip(product(range(m), repeat=3), database):
        for axis in range(3):
            a, b = (j for j in range(3) if j != axis)
            term = ring.mul((value, 0), ring.mul(q[a][ix[a]], q[b][ix[b]]))
            grad[axis][ix[axis]] = ring.add(grad[axis][ix[axis]], term)
    return grad


def reconstruct(ring, q1, q2, g1, g2, mask):
    values = []
    for q, grad in ((q1, g1), (q2, g2)):
        values.append(ring.dot(q[0], grad[0]))
        slope = ring.zero
        for axis in range(3):
            slope = ring.add(slope, ring.dot(mask[axis], grad[axis]))
        values.append(slope)
    return ring.dot(((-4, -7), (-2, -3), (5, 7), (-1, -2)), values)


def check_database(ring, database, mask, m):
    for j, point in enumerate(product(range(m), repeat=3)):
        q1 = query(ring, point, mask, ring.one, m)
        q2 = query(ring, point, mask, ring.t, m)
        g1 = gradients(ring, database, q1, m)
        g2 = gradients(ring, database, q2, m)
        assert reconstruct(ring, q1, q2, g1, g2, mask) == (database[j], 0)


def main():
    rng = Random(78)
    cases = 0
    for p in (2, 3, 5, 7, 11, 13):
        ring = QuadraticRing(p)
        residues = tuple(product(range(p), repeat=2))
        assert ring.mul(ring.t, (-1, 1)) == ring.one
        for multiplier in (ring.one, ring.t):
            for target in (ring.zero, ring.one):
                images = {ring.add(target, ring.mul(multiplier, r)) for r in residues}
                assert len(images) == p * p
        if p <= 3:
            for r0, r1, r2 in product(residues, repeat=3):
                for value in range(p):
                    check_database(ring, (value,), ((r0,), (r1,), (r2,)), 1)
                    cases += 1
        for m in (2, 3):
            for _ in range(16):
                db = tuple(rng.randrange(p) for _ in range(m**3))
                mask = tuple(tuple(rng.choice(residues) for _ in range(m)) for _ in range(3))
                check_database(ring, db, mask, m)
                cases += m**3
    print(f"{cases:,} exact retrievals and all coordinate query permutations passed.")


if __name__ == "__main__":
    main()
