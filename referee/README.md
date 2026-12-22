# Referee's independent verification

A separate referee agent wrote these programs before it read `code/sieve.py` and `code/direct_check.py`.
They follow a different reduction from the one in the paper:

- τ(H) = N − α(H) ≥ d, so Σ_C (e_C − τ_C) ≤ 3 over the nontrivial components.
- Hence there are at most 3 components other than K1 and K2, with at most 12 vertices in total.
- Every condition becomes independent of d once d ≥ 14.

The comments and printed output are in Spanish, as the referee wrote them.

| Script | What it does | Log |
|---|---|---|
| `enum.py` | Connected graphs with e = 1..9 edges, up to isomorphism (1, 1, 3, 5, 12, 30, 79, 227, 710; OEIS A002905). Writes `conexos9.pkl`. | `logs/enum.log` |
| `filtro.py` | All graphs H on 2d+1 vertices with q ≤ d+3 for d = 4, 5, 6 (256, 752, 2228, counting the empty graph), filtered by α(H) ≤ d+1 and the deletion lemma (survivors 18, 5, 5). Writes `surv_d*.pkl`, which no other script reads. | `logs/filtro.log` |
| `filtro2.py` | The same for d = 4..16 with the e − τ pruning. For every d ≥ 5 the same five families remain. | `logs/filtro2.log` |
| `cierre.py` | Rules out every survivor for d = 4..16 with nullity bounds proved by hand and the P3/C4 t-rigidity lemmas. | `logs/cierre.log` |
| `constr.py` | The construction in exact arithmetic (c = 5/13, s = 12/13), d = 4..30. | `logs/constr.log` |

Requirements: Python 3 with `networkx`. The `.pkl` files are not shipped; they are regenerated as follows.

```
cd referee
python3 -W ignore enum.py 9 conexos9.pkl     # must run first: filtro.py, filtro2.py and cierre.py read conexos9.pkl
python3 -W ignore filtro.py 4 5 6
python3 -W ignore filtro2.py 16
python3 -W ignore cierre.py
python3 -W ignore constr.py
```

The top-level `run_checks.sh` runs them in a scratch copy and compares the output with `logs/` when you set `PYREF=<python with networkx>`.
