"""Exact arithmetic for the two-input, branch-17 comparison in c/0012.

Python 3.10+, standard library. The certificate uses traces of a rational
matrix similar to the symmetric support block. No eigensolver or rounding.
"""
from fractions import Fraction as F
from math import comb


def require(test):
    if not test:
        raise ArithmeticError("certificate failed")


n, q = 16, 256
b = q - 1
scale = 2**50
sigma = F(9, 128)


def exact_support(w):
    """Number of graph words on one specified nonempty support."""
    return sum((-1)**j * comb(w, j) * (q**(w-n-j) - 1) for j in range(w-n))


def traces():
    # Check all support counts by back-substitution into the projection counts.
    for w in range(1, 2*n+1):
        total = 1 + sum(comb(w, i) * exact_support(i) for i in range(1, w+1))
        require(total == q**max(0, w-n))
    # Integer numerator of the common support block in the weight basis.
    den = b**n * (q**n - 1)
    mat = [[scale * comb(n, j) *
            (b**(n-i) * (q**n - 1) * exact_support(i+j) - b**(n+j))
            for j in range(1, n+1)] for i in range(1, n+1)]
    sizes = [comb(n, i) * b**i for i in range(1, n+1)]
    for i, row in enumerate(mat):
        require(sum(row) == 0)
        for j in range(n):
            require(sizes[i]*row[j] == sizes[j]*mat[j][i])
    moments = []
    for _ in range(4):
        mat = [[sum(x*y for x, y in zip(row, col)) for col in zip(*mat)]
               for row in mat]
        den *= den
        moments.append(F(sum(row[i] for i, row in enumerate(mat)), den))
    u, v = moments[-2:]
    require(F(5419, 100) < u < F(5420, 100))
    require(F(277788, 100) < v < F(277789, 100))
    require(v > u * F(8, 5)**8)
    require(u < F(33, 20)**8)
    require(u * (u*u-v) < 2*v * F(11, 10)**8)
    print("Support projections, detailed balance, eighth and sixteenth moments passed.")


def remainder(s):
    """Squared norm estimate for the three blocks outside the support corner."""
    total = sum((k+1)*s**(2*k) for k in range(11, 2*n+1))
    for k in range(2, 11):
        choices = sum(comb(2*n-k, n-h) for h in range(1, k))
        total += (comb(2*n, k)*s**(2*k) * F(16, 15)**(2*n-k)
                  * choices / q**(n-k))
    return total


def norm_bounds():
    require(remainder(sigma**2)*scale**2 < F(3, 10)**2)
    require(remainder(sigma) + F(33, 20)**2 / scale**2 < F(1, 2**72))
    print("Two-round upper bound and four-round perturbation bound passed.")


def schedules():
    # Enumerate all sets of interior mixing positions through round 18.
    for r in range(2, 19):
        largest = 0
        for mask in range(1 << (r-1)):
            if any(mask & (mask >> step) for step in (1, 2, 3)):
                continue
            largest = max(largest, mask.bit_count())
        require(largest == (r+2)//4)
    keep = set(range(8, 192, 8))
    join = {i for i in keep if i % 32}
    for positions, m in [(keep, 23), (join, 18)]:
        points = [0, *sorted(positions), 192]
        require(len(positions) == m)
        require(all(v-u >= 8 for u, v in zip(points, points[1:])))
    # Four residue classes. Each increase by four adds 72 on the left and 50 on the right.
    for r in range(24, 28):
        require(36 * (r//2 - 1) > 80 + 50*((r+2)//4))
    print("Boundary counts, both 192-layer conventions and comparison exponents passed.")


if __name__ == "__main__":
    traces()
    norm_bounds()
    schedules()
