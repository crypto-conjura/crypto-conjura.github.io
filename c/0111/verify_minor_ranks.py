"""Check which original variable types compatible rank witnesses can cover."""

from collections import Counter
from itertools import combinations

from verify_projections import profile


def possible_witnesses(f):
    full = len(f)-1
    return tuple(j for j in range(1, full)
                 if f[j] < f[full]
                 and all(f[j]-f[j ^ (1 << i)] < f[1 << i]
                         for i in range(full.bit_length()) if j >> i & 1))


def slack(f, a, b):
    return f[a] + f[b] - f[a | b] - f[a & b]


def compatible_families(f, candidates, threshold):
    adjacent = {a: {b for b in candidates if a != b and slack(f, a, b) <= threshold}
                for a in candidates}

    def visit(remaining, chosen, union):
        yield chosen, union
        for a in sorted(remaining):
            remaining.remove(a)
            yield from visit(remaining & adjacent[a], (*chosen, a), union | a)

    yield from visit(set(candidates), (), 0)


def check_full_cover(f, family):
    """Check the type sets and rank premises of the two representations."""
    secret = 128
    assert len(family) == 3
    assert all(f[a | b] == f[255] for a, b in combinations(family, 2))
    core = family[0] & family[1] & family[2]
    assert not core & secret and core.bit_count() == 4 and f[core] == 200
    assert f[core] == sum(f[1 << i] for i in range(7) if core >> i & 1)
    a, b, c = sorted(mask ^ core for mask in family)
    if a & b == a & c == b & c == 0:
        assert (a | b | c) == (255 ^ core)
        assert (a.bit_count(), b.bit_count(), c.bit_count()) == (1, 1, 2)
        assert c & secret
        return "disjoint"
    assert a.bit_count() == 1 and not a & secret
    assert b & c == secret and (b ^ secret).bit_count() == (c ^ secret).bit_count() == 1
    assert a & (b | c) == 0 and (a | b | c) == (255 ^ core)
    assert f[core | secret] == f[core] + f[secret]
    assert f[core | a | secret] == f[255]
    return "shared secret"


def rotate(mask, offset, sign):
    return (mask & 128) | sum(1 << ((sign*i+offset) % 7)
                              for i in range(7) if mask >> i & 1)


def check_boundary_edges(f, candidates):
    edges = [(a, b) for a, b in combinations(candidates, 2) if slack(f, a, b) == 25]
    assert len(edges) == 42
    representatives = {
        min((rotate(a, offset, sign), rotate(b, offset, sign))
            for offset in range(7) for sign in (-1, 1))
        for a, b in edges
    }
    assert representatives == {(43, 159), (43, 190), (43, 207)}
    for j, l in sorted(representatives):
        w = j & l
        a = j ^ w
        b, d = (1 << i for i in range(7) if (l ^ w) >> i & 1)
        q = b | d | 128
        assert w.bit_count() == 3 and not w & 128 and f[w] == 150
        assert a.bit_count() == 1 and not a & 128
        assert f[j] == 192 and f[l] == 250 and f[j | l] == 267
        assert f[w | q] == 250
        assert f[w | a | b] == f[w | a | d] == 234

        def g(u, m, k):
            counts = {a: 17*m-1, b: k, d: 75*m-1-k}
            return m*(f[u | w]-f[w]) - sum(n for i, n in counts.items() if i & u)

        def available(u, m, k):
            counts = {a: 17*m-1, b: k, d: 75*m-1-k}
            return sum(m*f[1 << i] - counts.get(1 << i, 0)
                       for i in range(8) if u >> i & 1)

        ranges = (
            ((25, -1), (33, -1), (a, a | d, q)),
            ((33, 0), (42, -1), (a, q)),
            ((42, 0), (50, 0), (a, a | b, q)),
        )
        for low, high, kept in ranges:
            # The tested differences are affine in (m,k). Along an endpoint
            # their first value and slope certify nonnegativity for all m >= 1.
            def nonnegative(difference):
                for slope, intercept in (low, high):
                    first = difference(1, slope+intercept)
                    second = difference(2, 2*slope+intercept)
                    if first < 0 or second < first:
                        return False
                return True

            for u in range(1, 256):
                if u & w or u in kept:
                    continue
                assert (
                    nonnegative(lambda m, k: g(u, m, k)-(25*m+2))
                    or nonnegative(lambda m, k: g(u, m, k)-available(u, m, k))
                    or any(u & v == v and nonnegative(
                        lambda m, k: g(u, m, k)-g(v, m, k)-available(u ^ v, m, k)
                    ) for v in kept)
                ), (j, l, low, u)


def main():
    f = [profile(mask) for mask in range(256)]
    assert f[255] == 267
    candidates = possible_witnesses(f)
    assert len(candidates) == 28
    families = list(compatible_families(f, candidates, 24))
    assert len(families) == 1310
    covering = Counter(check_full_cover(f, family) for family, union in families if union == 255)
    assert covering == {"disjoint": 21, "shared secret": 7}
    assert sum(union == 255 for _, union in compatible_families(f, candidates, 25)) == 525
    check_boundary_edges(f, candidates)
    print("Verified 1,310 compatible witness families and the two forms of all 28 full covers.")
    print("Verified all 42 boundary edges using three dihedral representatives.")


if __name__ == "__main__":
    main()
