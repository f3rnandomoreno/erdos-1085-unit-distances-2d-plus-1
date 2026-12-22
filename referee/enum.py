# Enumeracion propia (arbitro) de grafos H en 2d+1 vertices con q<=d+3 aristas.
import sys, itertools, pickle
import networkx as nx
from networkx.algorithms.graph_hashing import weisfeiler_lehman_graph_hash as wl

def connected_by_edges(maxe):
    # devuelve dict e -> lista de grafos conexos con e aristas (sin K1)
    res = {1: [nx.path_graph(2)]}
    for e in range(2, maxe+1):
        buckets = {}
        out = []
        for G in res[e-1]:
            n = G.number_of_nodes()
            cands = []
            for v in G.nodes:
                H = G.copy(); H.add_edge(v, n); cands.append(H)
            for u, v in itertools.combinations(G.nodes, 2):
                if not G.has_edge(u, v):
                    H = G.copy(); H.add_edge(u, v); cands.append(H)
            for H in cands:
                h = wl(H, iterations=4)
                lst = buckets.setdefault(h, [])
                if any(nx.is_isomorphic(H, K) for K in lst):
                    continue
                lst.append(H); out.append(H)
        res[e] = out
    return res

if __name__ == "__main__":
    maxe = int(sys.argv[1])
    res = connected_by_edges(maxe)
    print({e: len(v) for e, v in res.items()})
    with open(sys.argv[2], "wb") as f:
        pickle.dump({e: [list(G.edges) for G in v] for e, v in res.items()}, f)
