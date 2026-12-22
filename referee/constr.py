# Comprobacion propia de la construccion: Gram exacto, puntos ±e_i/sqrt2 y x=(c e1+s e2)/sqrt2, c=5/13,s=12/13
from fractions import Fraction as Q
from itertools import combinations
for d in range(4, 31):
    c, s = Q(5,13), Q(12,13)
    P = [[Q(0)]*d for _ in range(2*d)]
    for i in range(d): P[2*i][i] = Q(1); P[2*i+1][i] = Q(-1)
    x = [Q(0)]*d; x[0]=c; x[1]=s; P.append(x)
    # coordenadas *sqrt2: unidad <=> dist^2 = 2 ; distintos <=> dist^2 > 0
    D = [sum((a-b)**2 for a,b in zip(p,q)) for p,q in combinations(P,2)]
    assert min(D) > 0
    u = sum(1 for t in D if t == 2)
    assert u == 2*d*d-4, d
print("ok d=4..30 con c=5/13, s=12/13")
