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
    assert all(f[rotate(u, offset, sign)] == f[u]
               for u in range(256) for offset in range(7) for sign in (-1, 1))
    secret = 128
    for j, l in sorted(representatives):
        w = j & l
        a = j ^ w
        b, d = (1 << i for i in range(7) if (l ^ w) >> i & 1)
        c = 255 ^ (j | l)
        assert w.bit_count() == 3 and not w & secret and f[w] == 150
        assert a.bit_count() == c.bit_count() == 1 and not (a | c) & secret
        assert l == w | b | d | secret
        assert f[j] == 192 and f[l] == 250 and f[j | l] == 267
        small_deficits = {}
        for u in candidates:
            if u & w != w:
                missing = w & ~u
                deficit = 50*missing.bit_count() - f[w | u] + f[u]
                assert deficit == 8 or deficit >= 17
                if deficit == 8:
                    assert missing.bit_count() == 1
                    outside = u & ~w
                    assert outside in {a | b, a | d, a | c, c | d}
                    assert f[w | u] == 234
                    key = (missing, outside)
                    assert key not in small_deficits
                    small_deficits[key] = u
        assert len(small_deficits) == (2 if (j, l) == (43, 190) else 3)
        for missing in set(key[0] for key in small_deficits):
            assert sum((missing, a | x) in small_deficits for x in (b, d)) <= 1

        # Remove the sets that have full rank or are implied by a
        # smaller set bound and the available points outside that set.
        essential = {}
        for u in range(1, 256):
            if u & w or f[w | u] == 267:
                continue
            if any(
                v & u == v and f[w | v] + sum(f[1 << i] for i in range(8)
                                               if (u ^ v) >> i & 1) <= f[w | u]
                for v in range(u)
            ):
                continue
            essential[u] = f[w | u] - f[w]
        expected = {a: 42, a | b: 84, a | d: 84, a | c: 84,
                    c | d: 84, b | d | secret: 100}
        if (j, l) == (43, 190):
            expected.update({c: 42, b | c: 84})
        else:
            expected[b | c | secret] = 100
        assert essential == expected, (j, l, essential)


def check_nonrepresentable_example(f):
    # Fully contract the three core seats, then use these five ordered
    # types for DFZ (3). An affine form is stored as (slope, constant).
    w = 11
    types = (16, 32, 4, 64, 128)
    contracted = ((2, -1), (3, 0), (1, 0), (1, 0), (0, 0))
    retained = ((48, 1), (39, 0), (49, 0), (49, 0), (32, 0))

    def nonnegative(form):
        return form[0] >= 0 and sum(form) >= 0

    for i, j in enumerate(types):
        c, y = contracted[i], retained[i]
        assert nonnegative(c) and nonnegative(y)
        assert nonnegative((f[j]-c[0]-y[0], -c[1]-y[1]))
    assert f[w] == 150
    subsets = [tuple(i for i in range(5) if mask >> i & 1) for mask in range(32)]
    g = []
    for indices in subsets:
        value = f[w | sum(types[i] for i in indices)] - f[w]
        form = (value-sum(contracted[i][0] for i in indices),
                -sum(contracted[i][1] for i in indices))
        assert nonnegative(form)
        g.append(form)

    h = []
    for mask in range(32):
        terms = [
            tuple(g[j][k] + sum(retained[i][k] for i in subsets[mask & ~j])
                  for k in range(2)) for j in range(32)
        ]
        slope, offset = min(terms)
        assert all(nonnegative((s-slope, o-offset)) for s, o in terms)
        h.append((slope, offset))

    a, b, c, d, s = (1, 2, 4, 8, 16)

    def information(x, y, given=0):
        return tuple(h[x | given][k] + h[y | given][k]
                     - h[x | y | given][k] - h[given][k] for k in range(2))

    terms = (information(a, c), information(a, b, d),
             information(b, s, c), information(a, d, c | s),
             information(a, b))
    assert terms == ((0, 0), (2, 0), (2, -1), (4, 0), (8, 0))
    assert h[31] == (110, 1)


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
    assert all(slack(f, a, b) <= 25 or slack(f, a, b) >= 50
               for a, b in combinations(candidates, 2))
    check_boundary_edges(f, candidates)
    check_nonrepresentable_example(f)
    print("Verified 1,310 compatible witness families and the two forms of all 28 full covers.")
    print("Verified the rank and core checks for all 42 slack-25 edges.")
    print("Verified a DFZ violation at rank 110m+1 for every integer m >= 1.")


if __name__ == "__main__":
    main()
