import sys, itertools, pickle
import networkx as nx

conn = pickle.load(open("conexos9.pkl", "rb"))
comps = []
for e, lst in conn.items():
    for E in lst:
        G = nx.Graph(E)
        n = G.number_of_nodes()
        # alfa exacto
        a = max(len(c) for c in nx.find_cliques(nx.complement(G)))
        # cobertura maxima por j vertices
        mc = [0]
        for j in range(1, min(n, 8)+1):
            mc.append(max(sum(1 for (u, v) in G.edges if u in S or v in S)
                          for S in map(set, itertools.combinations(G.nodes, j))))
        comps.append(dict(E=E, n=n, e=e, alpha=a, maxcov=mc, deg=max(dict(G.degree).values())))

def name(c):
    return f"n{c['n']}e{c['e']}"

def run(d, use_del=True):
    N = 2*d+1; Q = d+3
    tot = 0; tot_alpha = 0; surv = []
    idx = list(range(len(comps)))
    def rec(start, chosen, q, n):
        nonlocal tot, tot_alpha
        if q >= 1 and True:
            # registrar H actual (q aristas, n vertices no aislados), relleno con aislados
            pass
        # enumerar multiconjuntos
        yield list(chosen), q, n
        for i in range(start, len(comps)):
            c = comps[i]
            if q + c['e'] > Q or n + c['n'] > N:
                continue
            chosen.append(i)
            yield from rec(i, chosen, q + c['e'], n + c['n'])
            chosen.pop()
    for ch, q, n in rec(0, [], 0, 0):
        tot += 1
        a = N - n
        alpha = a + sum(comps[i]['alpha'] for i in ch)
        if alpha > d+1:
            continue
        tot_alpha += 1
        ok = True
        if use_del:
            # knapsack de cobertura
            best = [0] + [-1]*(d-2)
            for i in ch:
                mc = comps[i]['maxcov']
                nb = best[:]
                for s in range(d-1):
                    if best[s] < 0: continue
                    for j in range(1, len(mc)):
                        if s + j <= d-2:
                            nb[s+j] = max(nb[s+j], best[s] + mc[j])
                best = nb
            for s in range(1, d-1):
                if best[s] > q - d - 1 + s:
                    ok = False; break
        if ok:
            surv.append((ch, q, a))
    return tot, tot_alpha, surv

if __name__ == "__main__":
    for d in map(int, sys.argv[1:]):
        for ud in (True, False):
            tot, ta, surv = run(d, ud)
            print(f"d={d} borrado={ud}: H totales={tot}  con alfa<=d+1: {ta}  supervivientes: {len(surv)}")
            if ud or len(surv) < 40:
                for ch, q, a in surv:
                    desc = " + ".join(f"{name(comps[i])}{sorted(comps[i]['E'])}" for i in ch)
                    print(f"   q={q} aislados={a}: {desc}")
        pickle.dump(run(d, True)[2], open(f"surv_d{d}.pkl", "wb"))
