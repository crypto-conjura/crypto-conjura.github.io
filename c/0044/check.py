"""Finite tests of the prediction, degree and weighted rank bounds in the note on c/0044."""
from collections import Counter
from itertools import combinations, product
from math import comb, prod


def compress(points, m):
    if not m:
        return {0} if points else set()
    counts = Counter(p[:-1] for p in points)
    left = compress(set(counts), m-1)
    right = compress({a for a, n in counts.items() if n >= 2}, m-1)
    assert right <= left
    return left | {a | (1 << (m-1)) for a in right}


def ranks(points, m, prime):
    # Exact row reduction over F_2 and F_3, one monomial at a time.
    basis = {}
    for d in range(m+1):
        for A in combinations(range(m), d):
            row = [prod(p[i] for i in A) % prime for p in points]
            for j, r in basis.items():
                if row[j]:
                    row = [(x-row[j]*y) % prime for x, y in zip(row, r)]
            if any(row):
                j = next(j for j, x in enumerate(row) if x)
                basis[j] = [x*pow(row[j], -1, prime) % prime for x in row]
        yield len(basis)


def check(prime, m):
    grid = list(product(range(prime), repeat=m))
    # A prefix-dependent process with atom cap 9/10, with positive
    # probability on every symbol. Denominators are scale**m.
    scale = 10*(prime-1)
    weights = [prod(9*(prime-1) if x == sum(p[:j]) % prime else 1
                    for j, x in enumerate(p)) for p in grid]
    assert sum(weights) == scale**m
    for mask in range(1 << len(grid)):
        points = [p for j, p in enumerate(grid) if mask >> j & 1]
        mass = sum(x for j, x in enumerate(weights) if mask >> j & 1)
        family = compress(points, m)
        assert mass*10**m <= scale**m*sum(9**(m-a.bit_count()) for a in family)
        for d, rank in enumerate(ranks(points, m, prime)):
            assert rank >= sum(a.bit_count() <= d for a in family)
            for r in range(max(1, d), m+1):
                if rank < comb(r, d):
                    assert mass*10**m <= scale**m*sum(
                        comb(m, i)*9**(m-i) for i in range(r))
    return 1 << len(grid)



def insert(basis, row, p):
    """Sparse echelon form. Return whether the row increases rank."""
    r = {j: x % p for j, x in row.items() if x % p}
    while r:
        j = min(r)
        if j not in basis:
            m = pow(r[j], -1, p)
            basis[j] = {k: m*x % p for k, x in r.items()}
            return True
        c = r[j]
        for k, x in basis[j].items():
            z = (r.get(k, 0)-c*x) % p
            if z:
                r[k] = z
            else:
                r.pop(k, None)
    return False


def predict(forms, r, values, clean=False):
    # Exact F_3 version of the prediction and rank test on page 2.
    basis, active = {}, set()
    errors, visits, late, first = 0, set(), 0, 0
    for (g, coefficients), y in zip(forms, values):
        scale, prediction = r+g, 0
        if g in active:
            test = dict(basis)
            # Last index is an inhomogeneous constant.
            possible = insert(test, {scale: 1, r+2: -1}, 3)
            assert possible
            if r+2 in test:
                assert not clean
            else:
                v = [0]*(r+2)+[1]
                for j in sorted(test, reverse=True):
                    v[j] = -sum(v[k]*x for k, x in test[j].items() if k != j) % 3
                assert v[scale] == 1
                prediction = sum(x*y for x, y in zip(coefficients, v)) % 3
        elif y:
            active.add(g)
            late += int(g in visits)
            first += 1
        visits.add(g)
        if g in active:
            row = dict(enumerate(coefficients))
            row[scale] = -y
            grew = insert(basis, row, 3)
            if clean and y != prediction:
                assert grew
        errors += int(y != prediction)
    if clean:
        assert errors <= len(basis) < r+2
    return errors, late, first


def prediction_checks():
    # Every sequence of four scalar forms and two group labels over F_3.
    # The longer fixed sequence also exercises repeated and vanishing forms.
    count = late = silent = tight = 0
    alphabet = list(product(range(2), product(range(3), repeat=1)))
    longer = ((0,(1,0)),(1,(0,1)),(0,(0,1)),(0,(1,1)),
              (1,(1,2)),(1,(1,0)),(0,(2,0)),(1,(1,1)))
    for r, sequences in [(1, product(alphabet, repeat=4)), (2, [longer])]:
        for forms in sequences:
            for source in product(range(3), repeat=r+2):
                values = [source[r+g]*sum(a*b for a, b in zip(f, source)) % 3
                          for g, f in forms]
                e, l, groups = predict(forms, r, values, clean=True)
                count += 1
                late += l > 0
                silent += groups == 0
                tight += e == r+1
    assert late and silent and tight
    print("Clean sequences, late activations, all silent, tight:",
          count, late, silent, tight)

    # Maximize the acceptance probability over *every* prefix-dependent
    # law with atom cap 9/10. At a node take the two highest child values.
    M = len(longer)
    hist = [predict(longer, 2, y)[0] for y in product(range(3), repeat=M)]
    for bound in range(-1, M+1):
        score = [int(e <= bound) for e in hist]
        for _ in range(M):
            nodes = [sorted(score[i:i+3]) for i in range(0, len(score), 3)]
            score = [9*z+y for x, y, z in nodes]
        assert score == [sum(comb(M, i)*9**(M-i) for i in range(bound+1))]
    print("Worst-case prefix law matched the binomial tail at all",
          M+2, "cutoffs on", len(hist), "observations.")


def lift(forms, b, d, p):
    """Group adjacent forms and share b fresh column scales, page 7."""
    out = []
    for i in range(0, len(forms), d):
        for j in range(b):
            poly = {}
            for h in range(d):
                for key, val in forms[i+h].items():
                    x = key+(j,)
                    poly[x] = (poly.get(x, 0)+val*pow(j+1, h, p)) % p
            out.append({x: c for x, c in poly.items() if c})
    return out


def coefficients(forms, d, p):
    # Index a monomial separately in each homogeneous block.
    from itertools import combinations_with_replacement
    degree = len(next(iter(forms[0])))
    basis = {}
    for factors in combinations_with_replacement(range(len(forms)), d):
        poly = {((),)*degree: 1}
        for f in factors:
            terms = {}
            for A, c in poly.items():
                for B, e in forms[f].items():
                    key = tuple(tuple(sorted(x+(y,))) for x, y in zip(A, B))
                    terms[key] = (terms.get(key, 0)+c*e) % p
            poly = {key: val for key, val in terms.items() if val}
        assert insert(basis, poly, p)
    assert len(basis) == comb(len(forms)+d-1, d)
    return len(basis)


def degree_checks():
    for b, d, h, p in [(4, 2, 3, 5), (6, 3, 3, 7)]:
        forms = [{(i,): 1} for i in range(b)]
        for height in range(2, h+1):
            forms = lift(forms, b, d, p)
            ranks_seen = [coefficients(forms, i, p) for i in range(1, d+1)]
            print("Degree, variables, outputs, independent monomials by degree:",
                  height, b*height, len(forms), ranks_seen)


if __name__ == "__main__":
    prediction_checks()
    degree_checks()
    count = check(2, 4) + check(3, 2)
    print("Verified the rank and probability bounds on", count, "subsets.")
