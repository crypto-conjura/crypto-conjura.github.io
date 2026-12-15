"""Exact word checks for the joint measurement in c/0039, pp. 4-6.

Each key records a power of sqrt(2) modulo two and a reduced word in
self-adjoint reflections A and B. There is no commuting rule for A and B.
Only the square of each external list coefficient is needed.
"""

from fractions import Fraction
from itertools import product


class Element(dict):
    def __add__(self, other):
        out = Element(self)
        for k, v in other.items():
            out[k] = out.get(k, 0) + v
            if not out[k]:
                del out[k]
        return out

    def __neg__(self):
        return (-1) * self

    def __sub__(self, other):
        return self + (-other)

    def __rmul__(self, q):
        return Element((k, q*v) for k, v in self.items() if q*v)

    def __mul__(self, other):
        out = Element()
        for (i, a), x in self.items():
            for (j, b), y in other.items():
                word = a
                for letter in b:
                    word = word[:-1] if word.endswith(letter) else word + letter
                q, r = divmod(i+j, 2)
                out = out + Element({(r, word): (2**q)*x*y})
        return out

    def star(self):
        return Element(((i, a[::-1]), x) for (i, a), x in self.items())


I = Element({(0, ""): 1})
A = Element({(0, "A"): 1})
B = Element({(0, "B"): 1})
sqrt2 = Element({(1, ""): 1})
c = sqrt2 - I
u = Fraction(1, 2)*sqrt2
D = I + 3*c


def high(t):
    v = t + u
    return c*t*t*v*v*(I+t)*(sqrt2-t)


def effect(branches):
    result = Element()
    for weight, op in branches:
        result += weight*op.star()*op
    return result


def verify():
    assert A*B != B*A and A*A == B*B == I
    assert sqrt2*sqrt2 == 2*I
    total_f, total_h, total_l = Element(), Element(), Element()
    for a, b in product([-1, 1], repeat=2):
        t = Fraction(1, 2)*(a*A+b*B)
        s = Fraction(1, 2)*(a*A-b*B)
        p = Fraction(1, 2)*(I+a*A)
        q = Fraction(1, 2)*(I+b*B)
        j = t*(t+u)
        f = effect([(c, s*j), (c*c, p*j), (c*c, q*j)])
        assert f == high(t)
        total_f += f
        low = effect([(I, p), (I, q)])  # scaled by 4
        assert low == I+t
        total_l += low
        # H scaled by D. Use R(-t) from the nonnegative decomposition.
        v = t + u
        parts = []
        for proj in (p, q):
            parts.append((u-c, proj*v))
            parts.append((sqrt2, proj*(u-t)*v))
        parts.append((c, s*(t+Fraction(1, 2)*I)*v))
        parts.append((Fraction(3, 4)*c, s*v))
        h = (I-c)*effect(parts)
        assert h == t+c+(I-c)*high(-t)
        total_h += h
    assert total_f == I and total_h == D and total_l == 4*I
    print("All twelve effects agree with their word expressions and sum in fours.")


if __name__ == "__main__":
    verify()
