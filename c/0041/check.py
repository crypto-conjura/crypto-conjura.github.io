"""Finite diagnostics for the fixed-directory theorem. Standard library only."""
from fractions import Fraction as F
from itertools import product
from math import ceil, lcm
from random import Random


def quota(n, e):
    # q*t >= a*(n-q), where t*(1+t)=a*(1-2e)
    return next(q for q in range(1, n+1)
                if (n-q)*(q+(1-e)*(n-q)) <= (1-2*e)*q*q)


def admissible(h, b, e):
    return b*(h+b) < (1-e)*(1-2*e)*h*h


def check_counts():
    count = 0
    for den in range(1, 16):
        for num in range((den+1)//2):
            e = F(num, den)
            if e.denominator != den:
                continue
            q = [0] + [quota(n, e) for n in range(1, 65)]
            for h in range(1, 33):
                m = int(e*h)
                for b in range(h+1):
                    if not admissible(h, b, e):
                        continue
                    assert h-2*m > b
                    # x,y honest counts. u,v extra counts. Maximal union.
                    for x in range(h-m, h+1):
                        for u in range(b+1):
                            assert q[x+u] <= x
                            for y in range(x, h+1):
                                for v in range(b+1):
                                    assert q[x+u]+q[y+v] > h+min(u+v, b)
                                    count += 1
    return count


def check_mixed():
    count = 0
    for e in map(F, ("0", "1/7", "1/5", "1/3", "3/7")):
        for h in range(1, 17):
            m = int(e*h)
            for local in range(h+1):
                r = F(local, h)
                p = (1-e)/(1-e+r)
                q = [ceil(p*n) for n in range(2*h+1)]
                for both in range(local, 2*local+1):
                    if r*(h+both) >= (1-e)*(1-2*e)*h:
                        continue
                    assert h-2*m > local
                    for x in range(h-m, h+1):
                        for u, v in product(range(local+1), repeat=2):
                            assert q[x+u] <= x
                            for y in range(h-m, x+1):
                                assert q[x+u]+q[y+v] > h+min(u+v, both)
                                count += 1
    return count


def worlds(e, s, local=None):
    if local is None:
        local = s
    z = e*(1+s)/(1-e)
    k = lcm(z.denominator, s.denominator, (2*e).denominator)
    ids = iter(range(int(2*k*(1+s+z))))
    def take(x):
        return {next(ids) for _ in range(int(k*x))}
    left, A, B, C, D, right = map(take, [z, s, 1, 1, s, z])
    L, M, R = left | A | B, B | C, C | D | right
    def sub(S):
        return set(sorted(S)[:int(k*(1-2*e))])
    G = {}
    for group, view in [(left | A, L), (B, A | B | sub(C)),
                        (C, D | C | sub(B)), (D | right, R)]:
        G.update(dict.fromkeys(group, view))
    assert L & M == B and R & M == C and not L & R and B and C
    for H in [L, M, R]:
        assert all(i in G[i] and len(H-G[i]) <= e*len(H) for i in H)
        assert all(len(G[i]-H) <= local*len(H) for i in H)
        assert len(set.union(*(G[i] for i in H))-H) <= s*len(H)
    return tuple(map(len, [L, M, R]))


def phase(G, e, inputs, direct, echo, pref, copies, selection, proposals, reports,
          require_courier=False):
    """Sets of (original signer,bit). Adversarial deliveries are extra-key only.
    Injected echoes of honest signers may be omitted since they arrive directly.
    Empty sets represent abstention. Both bits represent a double vote.
    """
    H = set(G)
    Q = {i: quota(len(g), e) for i, g in G.items()}
    def send(honest, extras):
        return {i: {(k, v) for k, v in honest | extras[i] if k in G[i]}
                for i in H}
    def relay(message, extras):
        return {i: {(k, v) for k, v in extras[i] | set.union(*(
                message[j] for j in H if not require_courier or j in G[i]))
                    if k in G[i]} for i in H}
    def test(i, messages, threshold):
        return {v for v in (0, 1)
                if sum(b == v for k, b in messages[i]) >= threshold}
    def clean(messages, seen):
        return {i: {(k, v) for k, v in messages[i] if (k, 1-v) not in seen[i]}
                for i in H}

    votes = send(set(inputs.items()), direct)
    usable = clean(votes, relay(votes, echo))
    P = {(i, b) for i in H for b in test(i, usable, Q[i])}
    if len({b for i, b in P}) > 1:
        return None
    first = send(P, pref)
    total = relay(first, copies)
    locks = {i: test(i, first, Q[i]) for i in H}
    weak = {i: test(i, total, len(G[i])-Q[i]+1) for i in H}
    assert len(set.union(*weak.values())) <= 1
    assert all(set.union(*locks.values()) <= w for w in weak.values())
    if len(set(inputs.values())) == 1:
        assert all(l == set(inputs.values()) for l in locks.values())
    temp = {i: next(iter(weak[i]), inputs[i]) for i in H}
    kings = send({(k, temp[k]) for k in H & selection}, proposals)
    heard = set()
    for i in H:
        candidates = G[i] & selection
        bits = {b for k, b in kings[i] if k in candidates}
        if len(candidates) == len(bits) == 1:
            heard.add((i, bits.pop()))
    raw = send(heard, reports)
    final = clean(raw, raw)
    out = {}
    for i in H:
        diff = sum(2*b-1 for k, b in final[i])
        out[i] = next(iter(locks[i]), int(diff > 0) if diff else temp[i])
    if len(selection) == 1 and selection <= H:
        k = next(iter(selection))
        if sum(k not in g for g in G.values()) <= e*len(H):
            assert set(out.values()) == {temp[k]}
    if len(set(inputs.values())) == 1:
        assert inputs == out
    return out


def deliveries():
    H = set(range(6))
    e = F(1, 6)
    G = dict.fromkeys(H, H)
    for i in (0, 3):
        G[i] = (H-{3-i}) | {6, 7}
    empty = dict.fromkeys(H, set())
    V = {**empty, 0: {(6, 0), (7, 0)}, 3: {(6, 1), (7, 1)}}
    args = (G, e, {i: i//3 for i in H}, V, empty, empty, empty, {2}, empty, empty)
    assert phase(*args, require_courier=True) is None
    assert phase(*args) is not None
    rng = Random(41)
    trials = 0
    for h, m, b in [(2, 0, 1), (5, 0, 3), (6, 1, 2), (9, 3, 1),
                    (13, 5, 1), (18, 8, 1)]:
        e = F(m, h)
        assert admissible(h, b, e)
        H = set(range(h))
        extra = set(range(h, h+b))
        def subset(S):
            return {x for x in sorted(S) if rng.randrange(2)}
        def noise():
            return {i: subset(set(product(extra, (0, 1)))) for i in H}
        for t in range(300):
            G = {i: (H-set(rng.sample(sorted(H-{i}), m))) | subset(extra) for i in H}
            inputs = {i: t % 2 if t % 5 == 0 else rng.randrange(2) for i in H}
            good = next(k for k in sorted(H) if sum(k not in g for g in G.values()) <= m)
            selection = {good} if t % 2 else subset(H | extra)
            assert phase(G, e, inputs, noise(), noise(), noise(), noise(),
                         selection, noise(), noise(), e == 0) is not None
            trials += 1
    return trials


def selectors():
    # All 4-bit words simultaneously, larger than needed prime 67.
    words = list(product((0, 1), repeat=4))
    isolated = set()
    for x in range(67):
        values = [sum(b*x**j for j, b in enumerate(w)) % 67 for w in words]
        isolated.update(w for w, y in zip(words, values) if values.count(y) == 1)
    assert isolated == set(words)


if __name__ == "__main__":
    assert __debug__, "run without -O"
    print("quota pairs", check_counts())
    for e, s in [(F(0), F(5, 8)), (F(1, 7), F(3, 7)), (F(1, 2), F(0))]:
        print("world sizes", e, s, worlds(e, s))
    print("joint quota pairs", check_mixed())
    assert worlds(F(0), F(1), F(1, 2)) == (2, 2, 2)
    assert worlds(F(0), F(3, 4), F(4, 7)) == (7, 8, 7)
    selectors()
    print("phase samples", deliveries(), "and courier negative control")
