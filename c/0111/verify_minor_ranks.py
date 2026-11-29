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


def main():
    f = [profile(mask) for mask in range(256)]
    assert f[255] == 267
    candidates = possible_witnesses(f)
    assert len(candidates) == 28
    families = list(compatible_families(f, candidates, 24))
    assert len(families) == 1310
    covering = Counter(check_full_cover(f, family) for family, union in families if union == 255)
    assert covering == {"disjoint": 21, "shared secret": 7}
    # This next graph includes full covers other than the two types used above.
    assert sum(union == 255 for _, union in compatible_families(f, candidates, 25)) == 525
    print("Verified 1,310 compatible witness families and the two forms of all 28 full covers.")


if __name__ == "__main__":
    main()
