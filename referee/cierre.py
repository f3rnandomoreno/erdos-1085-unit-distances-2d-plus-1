# Cierre propio de los supervivientes (alfa + borrado) con cotas de nulidad justificadas a mano:
#  camino P_n: k<=1 (Z=1);  K3: k<=1;  ciclos C_n: k<=2 (Z=2);  arana S(2,2,2): k<=2 (Z=2);
#  C5 y renacuajo T(3,2): k<=2 (rango 2 PSD imposible por ortogonalidad en R^2; indefinida => rango>=alfa+1=3)
#  P3 con k=1 y C4 con k=2 son t-rigidos.
import pickle, itertools, networkx as nx
from filtro import comps
from filtro2 import run
ref = {}
for n in range(3, 11): ref[f"P{n}"] = (nx.path_graph(n), 1, {1} if n == 3 else set())
for n in range(4, 11): ref[f"C{n}"] = (nx.cycle_graph(n), 2, {2} if n == 4 else set())
ref["K3"] = (nx.complete_graph(3), 1, set())
T = nx.Graph([(0,1),(0,2),(0,3),(1,4),(2,3)]); ref["T32"] = (T, 2, set())
S = nx.Graph([(0,1),(0,2),(0,3),(1,4),(2,5),(3,6)]); ref["S222"] = (S, 2, set())
def ident(E):
    G = nx.Graph(E)
    for k, (R, km, tf) in ref.items():
        if nx.is_isomorphic(G, R): return k, km, tf
    raise ValueError(E)
for d in range(4, 17):
    N = 2*d+1
    for core, a, q in run(d):
        info = [ident(comps[i]['E']) for i in core]
        sn = sum(comps[i]['n'] for i in core); b = (N - a - sn)//2
        best = -1
        for ks in itertools.product(*[range(km+1) for _, km, _ in info]):
            K = sum(ks)
            forced = any(k in tf for k, (_, _, tf) in zip(ks, info))
            dA = b + K - 1 if b >= 1 else -1
            dB = K - 1 if forced else K + 1
            best = max(best, dA, dB)
        if d in (4, 5) or best >= d:
            print(f"d={d} nucleos={[x[0] for x in info]} a={a} b={b} q={q}: dim R max <= {best}  {'SOBREVIVE' if best >= d else 'descartado'}")
print("fin")
