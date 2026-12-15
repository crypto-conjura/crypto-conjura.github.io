"""Small exact tests for row replay. Standard library. Keep assertions on.
The examples exercise finite implications, not the asymptotic bound."""
from collections import Counter
from itertools import combinations, permutations, product
from math import factorial, perm
from fractions import Fraction as F

out = Counter()


def diagonals():
    for n in range(1,5):
        allp = list(permutations(range(n)))
        # Each permutation selects a diagonal in a binary n by n matrix.
        bits = [sum(1 << (i*n+p[i]) for i in range(n)) for p in allp]
        for w in range(2**(n*n)):
            k = [((w >> (n*i)) & ((1<<n)-1)).bit_count() for i in range(n)]
            d = [(w & p).bit_count() for p in bits]
            for m in range(1,n+1):
                s = sum(perm(x,m) for x in d)
                assert s*perm(n,m) <= factorial(n)*sum(k)**m
                assert all(x**m <= (2*m)**m + 2**m*perm(x,m) for x in k)
                if 2*m<=n:
                    assert n**m<=2**m*perm(n,m)
                    assert sum(x**m for x in d)*n <= factorial(n)*(
                        n*(2*m)**m + 4**m*sum(x**m for x in k))
                out["matrix_moments"] += 1
            out["matrices"] += 1
    # A matrix whose columns were secretly chosen using the assignment
    # defeats the averaging argument.
    for n in range(4,9):
        m = n//2
        assert perm(n,m)**2 > n**m
        out["assignment_dependent"] += 1


def masks():
    # Exact first-moment guarantee for arbitrary interference sets.
    for C in range(3,46):
        for q in range(1,min(C//2,6)+1):
            n = C//(2*q)
            for d in range(q+1):
                got = F(perm(C-1-d,n-1),perm(C-1,n-1))
                assert got >= F(1,2)
                out["mask_sizes"] += 1


def interface(f, inv, A, a, b, fw, pair):
    if fw:
        x,y = pair
        if y == a:
            return f[x,b]
        if y in A:
            return None
        return f[pair]
    reply = inv[pair]
    return None if reply[1] in A else reply


def transcript(f, inv, A, a, b, seed):
    # A two-direction cache and an adaptive toy decision tree.
    # It queries the inverse of a known forward result on its second step.
    cache = [{},{}]
    tr = []
    for j in range(6):
        if j==0:
            fw,p = 1,(seed%2,a)
        elif j==1:
            fw,p = 0,tr[0][-1]
        else:
            x,y = tr[-1][-1]
            fw,p = (x+y+seed+j)%2,((x+seed+j)%2,(y+j+seed)%3)
        if p in cache[fw]:
            reply = cache[fw][p]
        else:
            reply = interface(f,inv,A,a,b,fw,p)
        tr.append((fw,p,reply))
        if reply is None:
            break
        cache[fw][p],cache[1-fw][reply] = reply,p
    return tr


def replay():
    domain = list(product(range(2),range(3)))
    for graph in permutations(domain):
        f = dict(zip(domain,graph))
        inv = {y:x for x,y in f.items()}
        for A in combinations(range(3),2):
            p = {A[0]:A[1], A[1]:A[0]}
            g = {(x,y): f[x,p.get(y,y)] for x,y in domain}
            rev = {y:x for x,y in g.items()}
            for a in A:
                for fw,u in product((0,1),domain):
                    assert interface(f,inv,A,a,p[a],fw,u)==interface(g,rev,A,a,a,fw,u)
                    out["oracle_equalities"] += 1
                    if not fw and inv[u]!=rev[u]:
                        out["wrong_if_inverse_allowed"] += 1
                for seed in range(4):
                    tr = transcript(f,inv,A,a,p[a],seed)
                    assert tr == transcript(g,rev,A,a,a,seed)
                    assert tr[1][-1] == tr[0][1]
                    out["adaptive_transcripts"] += 1


def witnesses():
    # Use actual permutations, both mixed lengths and the relabelled first
    # row. Each second step outside the private row can be old, a fresh
    # forward entry, or a fresh inverse entry. Enumerate the assignments.
    domain = list(product(range(2),range(3)))
    words = [(x,) for x in range(2)] + list(product(range(2),repeat=2))
    for graph in permutations(domain):
        f = dict(zip(domain,graph))
        for a,b in [(0,0),(0,1),(2,1)]:
            A = {a,b}
            def route(w):
                v = [(w[0],b)]
                if len(w)>1:
                    r,z=f[v[0]]
                    if z in A and z != a:
                        return None
                    v.append((r^w[1], b if z==a else z))
                return v
            for w1,w2 in combinations(words,2):
                x,y = route(w1),route(w2)
                if not x or not y or f[x[-1]][0] != f[y[-1]][0]:
                    continue
                outside = sorted({p for p in x+y if p[1] != b})
                for types in product('ofi',repeat=len(outside)):
                    kind = dict(zip(outside,types))
                    U = set(x+y)
                    old = {p for p in U if kind.get(p)=='o'}
                    fresh = U-old
                    vals = [p if kind.get(p)=='i' else f[p] for p in fresh]
                    z = [v[1] for v in vals]
                    r = [v[0] for v in vals]
                    out["labelled_wins"] += 1
                    if a in z or len(set(z))<len(z) or len(set(r))<len(r):
                        out["fresh_equalities"] += 1
                        continue
                    assert x[-1]!=y[-1]
                    assert all(kind.get(p)!='i' for p in U)
                    if len(old)==1:
                        p,=old
                        assert p[1] in z and f[p][0] in r
                        out["one_old"] += 1
                    else:
                        assert len(old)==2
                        u,v = old
                        assert u[1] in z and v[1] in z and f[u][0]==f[v][0]
                        out["two_old_same" if u[1]==v[1] else "two_old_distinct"] += 1


def covers():
    # Select a set from all column records, after seeing the successes.
    # A column permutation must permute the retained cells in the same way.
    choices = list(combinations(range(4),2))
    def selected(row):
        opt = max(choices,key=lambda c:sum(x in c for x in row))
        return tuple(x in opt for x in row)
    for row in product(range(-1,4),repeat=4):
        w = selected(row)
        for p in permutations(range(4)):
            assert selected([row[j] for j in p]) == tuple(w[j] for j in p)
            out["posthoc_covers"] += 1


def profiles():
    # One rate with a mixture of forward and inverse exposures. A light
    # final row and rate make the second occurrence count in either order.
    for l in range(2,11):
        for j in range(4*l+1):
            D=sum((F(min(z,l),l) for z in range(j)),F(0))
            if j<=l:
                assert j*j==j+2*l*D
            else:
                assert j<=8*D
            for g in range(9):
                if j<=l:
                    assert (j+g)**2<=2*j+4*l*D+2*g*g
                out["load_bounds"] += 1
    for m in range(2,9):
        for path in product(range(4),repeat=m):
            # Values 0,1 are forwards on rows 0,1, and 2,3 inverses.
            for l in (2,4):
                for d in (2,4):
                    f = marks = 0
                    seen,inv = Counter(),Counter()
                    for step in path:
                        y = step%2
                        if seen[y] and ((step<2 and seen[y]<=d) or (step>=2 and (f<=l or inv[y]))):
                            marks += 1
                        seen[y] += 1
                        inv[y] += step>=2
                        f += step<2
                    light = sum(1 for v in seen.values() if 1<v<=d and f<=l)
                    assert light<=marks
                    if f>l:
                        kept = sum(1 for y in seen if inv[y]>=2 and seen[y]<=d)
                        assert kept<=marks
                        if kept:
                            out["heavy_inverse_pairs"] += 1
                    out["duplicate_histories"] += 1


if __name__=="__main__":
    assert __debug__
    masks()
    diagonals()
    replay()
    witnesses()
    covers()
    profiles()
    for tag in ("heavy_inverse_pairs","one_old","two_old_same","two_old_distinct","wrong_if_inverse_allowed"):
        assert out[tag]>0, tag
    print(dict(out))
