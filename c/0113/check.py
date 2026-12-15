"""Rational certificates for the overlap estimates, using Python 3."""
from fractions import Fraction as F
from math import factorial


def exp_lower(x, n):
    # x >= 0. Maclaurin sum for exp(x).
    return sum(x**j / factorial(j) for j in range(n + 1))


def gaussian_integral(x, n):
    # Integral of exp(-z^2/2) from 0 to x. Odd truncations underestimate.
    return sum((-1)**j * x**(2*j + 1) /
               (2**j * factorial(j) * (2*j + 1)) for j in range(n + 1))


def verify():
    lo, hi = F(67, 100), F(68, 100)
    a, b = lo**2, hi**2
    pi_lo, pi_hi = F(314, 100), F(22, 7)
    assert 2 * gaussian_integral(lo, 3)**2 > pi_hi * F(49, 100)**2
    assert 2 * gaussian_integral(hi, 4)**2 < pi_lo * F(51, 100)**2
    # z exp(-z) increases on the interval. The ratios use Hermite polynomials.
    w2 = b / (exp_lower(b, 4) * pi_lo * F(2499, 10000))
    assert 2 * gaussian_integral(lo, 4)**2 < pi_lo / 4
    assert 2 * gaussian_integral(hi, 3)**2 > pi_hi / 4
    assert w2 < F(372, 1000) < F(3, 8)
    bounds = [w2, w2*(3-a)**2/12, w2*(15-10*a+b*b)**2/360,
              w2*(105-105*a+21*b*b)**2/20160]
    assert 15-10*b > 0 and 105-105*b-b**3 > 0
    caps = [F(i, 100) for i in (38, 21, 13, 8)]
    assert all(v < c for v, c in zip(bounds, caps))
    # Coefficients of exp(I) via the derivative of the exponential.
    coeff = [F(1)]
    for j in range(1, 6):
        coeff.append(sum(coeff[j-i]/(2*(2*i-1)) for i in range(1, j+1))/j)
    assert coeff[1:] == [F(1,2), F(5,24), F(23,240), F(2057,40320), F(2477,80640)]
    diff = [x-y for x,y in zip(coeff[1:], caps+[1-sum(caps)])]
    assert all(d < 0 for d in diff[1:])
    assert sum(d*F(81,100)**j for j,d in enumerate(diff)) > F(3,500)
    # Large overlap. Use a cubic minorant for exp(-x).
    x = b / F(19, 10)
    assert 1-x+x*x/2-x**3/6 > F(78,100)
    assert exp_lower(10*a, 6) > 50
    assert F(76,100)*4*F(141,100)/pi_hi > F(4,3)
    assert exp_lower(F(3), 9) > 20 and F(1,10) < F(32,100)**2
    assert F(99,100)*F(49,100)*F(4,3) - F(64,100) > F(1,200)
    # 1 - h(p)/log(2) <= (2p-1)^2/log(2), by log(x) <= x-1.
    assert 1 - F(2,100)**2/F(2,3) > F(1000,1001)
    assert 2*F(1,1000)*F(1,100) / F(2499,10000) < F(1,10000)
    assert F(1001,1000)*F(10001,10000) < 1 + F(2,1000)
    print("All rational bounds passed.")


if __name__ == "__main__":
    verify()
