# Direct check for a given d (e.g. 3, 4, 5, 6):
# enumerates ALL graphs H (up to isomorphism) with N = 2d+1 vertices and q <= d+3 edges,
# without the core-size and degree bounds used by sieve.py, and with a different generator
# (buckets by an invariant + backtracking isomorphism test). It applies (i) alpha(H) <= d+1,
# (ii) optionally the deletion lemma, (iii) the radical bound with the per-component nullity
# bounds (alpha, Z, Z_+, K3 lemma) and the t-rigidity lemmas (P3 with k=1, C4 with k=2).
# Usage: python3 direct_check.py d [--no-deletion]
import sys, time
from itertools import combinations
from collections import defaultdict

def adj(n, E):
    A = [set() for _ in range(n)]
    for i, j in E: A[i].add(j); A[j].add(i)
    return A

def inv(n, E):
    A = adj(n, E)
    col = [len(A[v]) for v in range(n)]
    for _ in range(3):
        col = [hash((col[v], tuple(sorted(col[u] for u in A[v])))) for v in range(n)]
    return (n, len(E), tuple(sorted(col)))

def iso(n, E, F):
    A, B = adj(n, E), adj(n, F)
    da = [len(a) for a in A]; db = [len(b) for b in B]
    order = sorted(range(n), key=lambda v: -da[v])
    m = {}; used = set()
    def rec(i):
        if i == n: return True
        v = order[i]
        for w in range(n):
            if w in used or db[w] != da[v]: continue
            ok = True
            for u, x in m.items():
                if (u in A[v]) != (x in B[w]): ok = False; break
            if ok:
                m[v] = w; used.add(w)
                if rec(i + 1): return True
                del m[v]; used.discard(w)
        return False
    return rec(0)

def connected_graphs(emax):
    """Connected graphs with 1 <= e <= emax (and K1), up to isomorphism, by edge extension."""
    buckets = defaultdict(list); out = [(1, frozenset())]
    layer = [(1, frozenset())]
    for e in range(1, emax + 1):
        new = []
        for n, E in layer:
            cands = [(n + 1, E | {(v, n)}) for v in range(n)]
            cands += [(n, E | {(i, j)}) for i, j in combinations(range(n), 2) if (i, j) not in E]
            for m, F in cands:
                F = frozenset(F); key = inv(m, F)
                if any(iso(m, F, G) for G in buckets[key]): continue
                buckets[key].append(F); new.append((m, F))
        out += new; layer = new
    return out

def alpha(n, E):
    A = adj(n, E); best = 0
    def rec(c, s):
        nonlocal best
        if s + len(c) <= best: return
        if not c: best = s; return
        v = min(c); rec(c - {v} - A[v], s + 1); rec(c - {v}, s)
    rec(frozenset(range(n)), 0); return best

def zf(n, E, psd):
    A = adj(n, E)
    def closure(B):
        B = set(B)
        while True:
            ch = False
            if psd:
                comp = {}; c = 0
                for v in range(n):
                    if v in B or v in comp: continue
                    st = [v]; comp[v] = c
                    while st:
                        x = st.pop()
                        for y in A[x]:
                            if y not in B and y not in comp: comp[y] = c; st.append(y)
                    c += 1
                for u in list(B):
                    per = defaultdict(list)
                    for x in A[u]:
                        if x not in B: per[comp[x]].append(x)
                    for lst in per.values():
                        if len(lst) == 1 and lst[0] not in B: B.add(lst[0]); ch = True
                    if ch: break
            else:
                for u in list(B):
                    w = [x for x in A[u] if x not in B]
                    if len(w) == 1: B.add(w[0]); ch = True
            if not ch: return B
    for s in range(n + 1):
        for B in combinations(range(n), s):
            if len(closure(B)) == n: return s

def main():
    d = int(sys.argv[1]); borrado = '--no-deletion' not in sys.argv
    N = 2 * d + 1; qmax = d + 3
    t0 = time.time()
    comps = connected_graphs(qmax)
    info = []
    for n, E in comps:
        e = len(E)
        if n > N: continue
        al = alpha(n, E)
        if n <= 2:
            info.append(dict(n=n, E=E, e=e, al=al, kind='K1' if n == 1 else 'K2')); continue
        kP = min(n - al, zf(n, E, True)); kI = min(n - al - 1, zf(n, E, False))
        degs = sorted(len(x) for x in adj(n, E))
        isK3 = (n == 3 and e == 3); isP3 = (n == 3 and e == 2); isC4 = (n == 4 and e == 4 and degs == [2, 2, 2, 2])
        if isK3: kP = min(kP, 1); kI = min(kI, 1)
        # nullities k that force t = 0 (t-rigid core): P3 with k=1, C4 with k=2
        tforce = {1} if isP3 else ({2} if isC4 else set())
        info.append(dict(n=n, E=E, e=e, al=al, kind='core', kP=kP, kI=kI, tforce=tforce))
    print(f"d={d} N={N}: connected components with <= {qmax} edges: {len(info)}", flush=True)
    nonK1 = [c for c in info if c['kind'] != 'K1']
    nonK1.sort(key=lambda c: c['e'])
    total = 0; survivors = []
    def rec(start, chosen, e, n):
        nonlocal total
        # pad with isolated vertices
        if n <= N:
            a = N - n; q = e
            if q >= 1: evaluate(chosen, a, q)
        for i in range(start, len(nonK1)):
            c = nonK1[i]
            if e + c['e'] > qmax: break
            if n + c['n'] > N: continue
            rec(i, chosen + [c], e + c['e'], n + c['n'])
    def evaluate(chosen, a, q):
        nonlocal total
        total += 1
        al = a + sum(c['al'] for c in chosen)
        if al > d + 1: return
        if borrado:
            # deletion lemma: for |S| = s <= d-2, cov(S) <= q-d-1+s, computed exactly on the union
            n = sum(c['n'] for c in chosen); E = []; off = 0
            for c in chosen:
                E += [(i + off, j + off) for i, j in c['E']]; off += c['n']
            for s in range(1, d - 1):
                lim = q - d - 1 + s
                if lim >= q: break
                bad = False
                for S in combinations(range(n), min(s, n)):
                    Ss = set(S)
                    if sum(1 for i, j in E if i in Ss or j in Ss) > lim: bad = True; break
                if bad: return
        cores = [c for c in chosen if c['kind'] == 'core']
        b = sum(1 for c in chosen if c['kind'] == 'K2')
        # choose for each core k in [0, kmax] and PSD/indefinite (<= 1 indefinite); maximise dim R
        best = -1
        def rec2(i, ksum, forced, indef):
            nonlocal best
            if i == len(cores):
                dA = (b + ksum - 1) if b >= 1 else -1      # Case A: t = 0 forced
                dB = ksum - 1 if forced else ksum + 1       # Case B
                best = max(best, dA, dB); return
            c = cores[i]
            for typ in ('P', 'I'):
                if typ == 'I' and indef: continue
                km = c['kP'] if typ == 'P' else c['kI']
                for k in range(0, km + 1):
                    rec2(i + 1, ksum + k, forced or (k in c['tforce']), indef or typ == 'I')
        rec2(0, 0, False, False)
        if best >= d:
            survivors.append(([(c['n'], sorted(c['E'])) for c in chosen], a, q, best))
    rec(0, [], 0, 0)
    print(f"graphs H examined (q <= d+3, up to isomorphism): {total}")
    print(f"survivors: {len(survivors)}")
    for s in survivors: print("  ", s)

if __name__ == '__main__':
    main()
