# Uniform-in-d finite sieve for Case B of the upper bound (paper, Section 5.3), and a
# (non-uniform) control run for Case A, whose actual proof is by hand (paper, Section 5.1).
#
# H = a*K1 + b*K2 + cores (connected components with >= 3 vertices), N = 2d+1, q = |E(H)| <= d+3.
# Necessary conditions used (all proved in the paper):
#  (i)   alpha(H) <= d+1                                   [unit simplex lemma]
#  (ii)  for every S with |S| = s <= d-2: cov(S) <= q-d-1+s  [deletion lemma]
#  (iii) radical: dim R >= d, where
#        Case A (some K2 with delta = 1): dim R = b1 + sum k_C - 1,
#        Case B (no K2 with delta = 1):   dim R <= sum k_C + 1, and = sum k_C - 1 if some core is t-rigid;
#        k_C <= min(n-alpha, Z+) if M_C is PSD; k_C <= min(n-alpha-1, Z) if M_C has a negative
#        eigenvalue (at most one block); K3: k <= 1.
# Case B bounds (paper, Section 5.3): sum_C (e_C - k_C) <= 4 - b, each term >= 1, hence at most 4
# cores, alpha_C + gamma_C <= 5, n_C <= 10, e_C <= 13, max degree <= 3, b <= 3,
# a <= sum n_C + 1 - 2 sum alpha_C. All of this is independent of d.
import sys, json, time, os
from itertools import combinations_with_replacement
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from graphs import gen_connected, alpha, Z, Zplus, cover_profile

NO_ZF = '--no-zf' in sys.argv   # sensitivity run: drop the zero forcing bounds


def core_data():
    allg = gen_connected(10, 13, 3)
    print(f"connected graphs generated (n<=10, e<=13, max degree<=3, up to isomorphism): {len(allg)}")
    cores = []
    for n, E in allg:
        if n < 3:
            continue
        e = len(E); gam = e - n + 1; al = alpha(n, E)
        if al + gam > 5:
            continue
        z = Z(n, E); zp = Zplus(n, E)
        if NO_ZF:
            kP, kI = n - al, n - al - 1
        else:
            kP, kI = min(n - al, zp), min(n - al - 1, z)
        if n == 3 and e == 3:          # Lemma (K3): rank >= 2
            kP, kI = min(kP, 1), min(kI, 1)
        degs = sorted(sum(1 for x in E if v in x) for v in range(n))
        # t-rigidity lemmas: P3 with k = 1 and C4 with k = 2 force t = 0
        tforce = {1} if (n == 3 and e == 2) else ({2} if (n == 4 and e == 4 and degs == [2, 2, 2, 2]) else set())
        cores.append(dict(n=n, E=sorted(E), e=e, gam=gam, al=al, Z=z, Zp=zp, kP=kP, kI=kI,
                          tforce=tforce, cov=cover_profile(n, E, n), cost=e - max(kP, kI)))
    print(f"candidate cores (connected, n>=3, alpha+gamma<=5): {len(cores)}")
    return cores


def excess_profile(C):
    """h[t] = max over sets T of t core vertices of cov(T) - t."""
    smax = sum(c['n'] for c in C)
    h = [0] + [-10**9] * smax
    for c in C:
        g = c['cov']; nh = [-10**9] * (smax + 1)
        for s1 in range(smax + 1):
            if h[s1] < -10**8:
                continue
            for s2 in range(len(g)):
                if s1 + s2 > smax:
                    break
                nh[s1 + s2] = max(nh[s1 + s2], h[s1] + g[s2] - s2)
        h = nh
    return h


def deletion_ok(h, a, b, d, q):
    smax = len(h) - 1
    for s in range(1, d - 1):
        best = -10**9
        for t in range(0, min(s, smax) + 1):
            rest = s - t
            if rest > b + b + a:
                continue
            # one vertex per K2 has excess 0; further K2 vertices and isolated vertices have excess -1
            best = max(best, h[t] - max(0, rest - b))
        if best > q - d - 1:
            return False
    return True


def max_nullity(C):
    k = sum(c['kP'] for c in C)
    for j in range(len(C)):
        k = max(k, k - C[j]['kP'] + C[j]['kI'])
    return k


def best_dim_caseB(C):
    """Largest possible dim R in Case B, using the t-rigidity lemmas."""
    best = -1
    def rec(i, ks, forced, indef):
        nonlocal best
        if i == len(C):
            best = max(best, ks - 1 if forced else ks + 1); return
        for typ in ('P', 'I'):
            if typ == 'I' and indef:
                continue
            km = C[i]['kP'] if typ == 'P' else C[i]['kI']
            for k in range(km + 1):
                rec(i + 1, ks + k, forced or k in C[i]['tforce'], indef or typ == 'I')
    rec(0, 0, False, False)
    return best


def name(c):
    return f"(n={c['n']}, E={c['E']})"


def main():
    t0 = time.time()
    print('mode:', 'alpha bounds only (no zero forcing)' if NO_ZF else 'alpha + Z + Z_+ bounds')
    cores = core_data()
    useful = [i for i, c in enumerate(cores) if c['cost'] <= 4]
    print(f"cores with e - k_max <= 4: {len(useful)}")
    for i in useful:
        c = cores[i]
        print(f"  core n={c['n']} e={c['e']} gamma={c['gam']} alpha={c['al']} Z={c['Z']} Z+={c['Zp']} "
              f"kPSD<={c['kP']} kIND<={c['kI']} e-kmax>={c['cost']} E={c['E']}")

    # ---------------- Case B (uniform in d) ----------------
    survB = []; ncomb = 0; ninst = 0
    for m in range(0, 5):
        for combo in combinations_with_replacement(useful, m):
            C = [cores[i] for i in combo]
            cost = sum(c['cost'] for c in C)
            if cost > 4:
                continue
            ncomb += 1
            sn = sum(c['n'] for c in C); se = sum(c['e'] for c in C); sal = sum(c['al'] for c in C)
            kmax = max_nullity(C); h = excess_profile(C)
            for b in range(0, 4 - cost + 1):                 # b <= 4 - sum(e - k) <= 3
                for a in range(0, max(0, sn + 1 - 2 * sal) + 1):
                    N = a + 2 * b + sn
                    if N % 2 == 0:
                        continue
                    d = (N - 1) // 2
                    if d < 4:
                        continue
                    ninst += 1
                    q = b + se
                    if q > d + 3 or a + b + sal > d + 1 or not deletion_ok(h, a, b, d, q):
                        continue
                    if kmax + 1 < d:
                        continue
                    survB.append(dict(cores=[name(c) for c in C], a=a, b=b, d=d, q=q,
                                      k_bounds=[(c['kP'], c['kI']) for c in C],
                                      dimR_bound_with_t_lemmas=best_dim_caseB(C)))
    print(f"Case B: core multisets examined: {ncomb}; instances (multiset, a, b): {ninst}")
    print(f"Case B: survivors of (i), (ii) and dim R <= sum k + 1: {len(survB)}")
    for s in survB:
        print("   ", json.dumps(s))
    left = [s for s in survB if s['dimR_bound_with_t_lemmas'] >= s['d']]
    print(f"Case B: survivors after the t-rigidity lemmas (P3, C4): {len(left)}")

    # ---------------- Case A: control only (proof is by hand) ----------------
    survA = 0; ninstA = 0
    for m in range(0, 5):
        for combo in combinations_with_replacement(useful, m):
            C = [cores[i] for i in combo]
            if sum(c['cost'] for c in C) > 2:               # Case A forces sum(e - k) <= 2
                continue
            sn = sum(c['n'] for c in C); se = sum(c['e'] for c in C); sal = sum(c['al'] for c in C)
            kmax = max_nullity(C); h = excess_profile(C)
            for b in range(1, 60):
                for a in range(0, max(0, sn + 1 - 2 * sal) + 1):
                    N = a + 2 * b + sn
                    if N % 2 == 0 or (N - 1) // 2 < 4:
                        continue
                    d = (N - 1) // 2; q = b + se; ninstA += 1
                    if q > d + 3 or a + b + sal > d + 1 or not deletion_ok(h, a, b, d, q):
                        continue
                    if b + kmax - 1 >= d:
                        survA += 1
    print(f"Case A control (b <= 59 only; the proof of Case A is by hand): instances {ninstA}, survivors {survA}")


if __name__ == '__main__':
    main()
