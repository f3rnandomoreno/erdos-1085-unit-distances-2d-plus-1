# Small-graph utilities (Python standard library only).
# A graph is (n, E) with E a frozenset of pairs (i, j), i < j, on vertices 0..n-1.
from itertools import combinations


def adj_list(n, E):
    A = [set() for _ in range(n)]
    for i, j in E:
        A[i].add(j); A[j].add(i)
    return A


def refine(n, A, colors):
    """Stable colour refinement (1-dimensional Weisfeiler-Leman)."""
    while True:
        sig = [(colors[v], tuple(sorted(colors[u] for u in A[v]))) for v in range(n)]
        keys = sorted(set(sig))
        new = [keys.index(s) for s in sig]
        if len(set(new)) == len(set(colors)):
            return new
        colors = new


def canon(n, E):
    """Exact canonical form by exhaustive individualisation-refinement."""
    A = adj_list(n, E)
    best = [None]

    def rec(colors):
        colors = refine(n, A, colors)
        if len(set(colors)) == n:
            code = tuple(sorted(tuple(sorted((colors[i], colors[j]))) for i, j in E))
            if best[0] is None or code < best[0]:
                best[0] = code
            return
        cnt = {}
        for c in colors:
            cnt[c] = cnt.get(c, 0) + 1
        c0 = min(c for c in cnt if cnt[c] > 1)
        for v in range(n):
            if colors[v] == c0:
                # v gets colour 2*c0, the rest of its cell 2*c0+1; larger colours are shifted
                rec([2 * c + (1 if c > c0 or (c == c0 and u != v) else 0) for u, c in enumerate(colors)])

    rec([0] * n)
    return (n, best[0])


def alpha(n, E):
    """Independence number (branch and bound)."""
    A = adj_list(n, E)
    best = 0

    def rec(cand, size):
        nonlocal best
        if size + len(cand) <= best:
            return
        if not cand:
            best = max(best, size); return
        v = min(cand)
        rec(cand - {v} - A[v], size + 1)
        rec(cand - {v}, size)

    rec(frozenset(range(n)), 0)
    return best


def zf_closure(n, A, B):
    B = set(B); changed = True
    while changed:
        changed = False
        for u in list(B):
            w = [x for x in A[u] if x not in B]
            if len(w) == 1:
                B.add(w[0]); changed = True
    return B


def Z(n, E):
    """Zero forcing number Z(G) (upper bound for the maximum nullity M(G))."""
    A = adj_list(n, E)
    for s in range(n + 1):
        for B in combinations(range(n), s):
            if len(zf_closure(n, A, B)) == n:
                return s


def psd_closure(n, A, B):
    B = set(B); changed = True
    while changed:
        changed = False
        white = [v for v in range(n) if v not in B]
        comp = {}; cid = 0
        for v in white:
            if v in comp:
                continue
            comp[v] = cid; st = [v]
            while st:
                x = st.pop()
                for y in A[x]:
                    if y not in B and y not in comp:
                        comp[y] = cid; st.append(y)
            cid += 1
        for c in range(cid):
            for u in list(B):
                w = [x for x in A[u] if x not in B and comp[x] == c]
                if len(w) == 1:
                    B.add(w[0]); changed = True
            if changed:
                break
    return B


def Zplus(n, E):
    """Positive semidefinite zero forcing number Z_+(G) (upper bound for M_+(G))."""
    A = adj_list(n, E)
    for s in range(n + 1):
        for B in combinations(range(n), s):
            if len(psd_closure(n, A, B)) == n:
                return s


def cover_profile(n, E, smax):
    """g[s] = maximum number of edges covered by s vertices (s = 0..smax)."""
    g = []
    for s in range(smax + 1):
        if s > n:
            g.append(len(E)); continue
        best = 0
        for S in combinations(range(n), s):
            Ss = set(S)
            best = max(best, sum(1 for i, j in E if i in Ss or j in Ss))
        g.append(best)
    return g


def gen_connected(nmax, emax, maxdeg):
    """All connected graphs (up to isomorphism) with n <= nmax, e <= emax, max degree <= maxdeg.
    Every such graph arises from K1 by adding pendant vertices or edges: delete an edge on a cycle,
    or a leaf of a tree; degrees and edge counts only decrease."""
    seen = {canon(1, frozenset())}; out = []
    frontier = [(1, frozenset())]
    while frontier:
        nxt = []
        for n, E in frontier:
            out.append((n, E))
            deg = [0] * n
            for i, j in E:
                deg[i] += 1; deg[j] += 1
            cands = []
            if len(E) < emax:
                if n < nmax:
                    cands += [(n + 1, E | {(v, n)}) for v in range(n) if deg[v] < maxdeg]
                cands += [(n, E | {(i, j)}) for i, j in combinations(range(n), 2)
                          if (i, j) not in E and deg[i] < maxdeg and deg[j] < maxdeg]
            for m, F in cands:
                c = canon(m, F)
                if c not in seen:
                    seen.add(c); nxt.append((m, frozenset(F)))
        frontier = nxt
    return out
