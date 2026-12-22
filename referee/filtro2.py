# Igual que filtro.py pero con poda e_C - tau_C (implicada por alfa<=d+1 y q<=d+3) para llegar a d grande.
import sys, pickle
from filtro import comps, name
def run(d):
    N = 2*d+1; Q = d+3
    surv = []
    for c in comps: c['tau'] = c['n'] - c['alpha']
    def rec(start, chosen, q, n, slack):
        yield list(chosen), q, n
        for i in range(start, len(comps)):
            c = comps[i]
            if q + c['e'] > Q or n + c['n'] > N or slack + c['e'] - c['tau'] > 3:
                continue
            chosen.append(i)
            yield from rec(i, chosen, q + c['e'], n + c['n'], slack + c['e'] - c['tau'])
            chosen.pop()
    for ch, q, n in rec(0, [], 0, 0, 0):
        a = N - n
        alpha = a + sum(comps[i]['alpha'] for i in ch)
        if alpha > d+1: continue
        best = [0] + [-1]*(d-2)
        for i in ch:
            mc = comps[i]['maxcov']; nb = best[:]
            for s in range(d-1):
                if best[s] < 0: continue
                for j in range(1, len(mc)):
                    if s + j <= d-2: nb[s+j] = max(nb[s+j], best[s] + mc[j])
            best = nb
        if all(best[s] <= q - d - 1 + s for s in range(1, d-1)):
            core = tuple(sorted(i for i in ch if comps[i]['e'] > 1))
            surv.append((core, a, q))
    return surv
if __name__ == '__main__':
  pats = {}
  for d in range(4, int(sys.argv[1])+1):
      s = run(d)
      key = sorted((core, a, q - d) for core, a, q in s)
      print(f"d={d}: {len(s)} supervivientes (alfa+borrado)")
      pats[d] = key
      for core, a, dq in key:
          print("    nucleos:", " + ".join(f"{name(comps[i])}{sorted(comps[i]['E'])}" for i in core) or "-", f"| aislados={a} | q=d+{dq}")
  print("lista estable d>=5:", all(pats[d] == pats[5] for d in pats if d >= 5))
