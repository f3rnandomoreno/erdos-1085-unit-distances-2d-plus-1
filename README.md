# Unit distances among 2d+1 points in R^d

Fernando Moreno Ruiz, 23 December 2026. Paper: `paper.tex` and `paper.pdf`.

## Result

Let f_d(n) be the maximum number of pairs at distance exactly 1 among n distinct points of R^d. For every d ≥ 4,

    f_d(2d+1) = C(2d+1, 2) − (d+4) = 2d² − 4.

Equivalently, among any 2d+1 points of R^d at least d+4 pairs are at distance different from 1.

| d | 4 | 5 | 6 | 7 | 8 | 10 |
|---|---|---|---|---|---|---|
| f_d(2d+1) | 28 | 46 | 68 | 94 | 124 | 196 |

**Context.**
- **n ≤ 2d.** The values are known; see the working report at https://erdosproblemaday.com/report/1085.
- **d = 4.** This case is a known theorem of Brass (1997) and van Wamelen (1999): f_4(n) = ⌊n²/4⌋ + n − 1 for n ≥ 5 not divisible by 8 or 10 (see Swanepoel, *Discrete Comput. Geom.* 41 (2009), §1). In particular f_4(9) = 28.
- **d ≥ 5.** We found no earlier statement of these values. That is a failed search, not a proof of novelty.
- **d = 3.** The formula fails: f_3(7) = 15.
- **Scope.** This is a finite-n result. It does not address the asymptotic question of Erdős Problem #1085.

**Extremal examples.**
- The cross-polytope {±e_i/√2} plus one point x with |x|² = 1/2 supported on two coordinates. Its non-unit graph is (d−2)K2 plus a bowtie.
- For even d, the optimised Lenz construction gives the same count, t_p(2d+1) + 2d = 2d² − 4. For d ≥ 6 it is of the same type as the first example.
- For d = 4, unequal radii give another extremal configuration: a unit regular pentagon plus 4 points on the orthogonal circle. Its non-unit graph is C5 + P4.

So the extremal configuration is not unique.

## What is proof and what is computation

- **Proved by hand.**
  - The lower bound.
  - All lemmas: the Gram identity and the radical, the nullity bounds (including the zero forcing bounds, with proofs), and the t-rigidity of P3 and C4.
  - The near-simplex bound and the deletion lemma.
  - Case A, where some isolated non-unit pair is antipodal.
  - The reduction of Case B to a finite list, uniform in d.
- **Finite exact computation, uniform in d.** `code/sieve.py` enumerates the list: 2420 connected graphs, 37 possible cores and 75 core multisets. It leaves 5 configurations, all with d = 4, and the t-rigidity lemmas rule them out. The program uses pure Python with integer arithmetic. Its Case A run is only a control, not part of the proof.
- **Independent checks.**
  - `code/direct_check.py` enumerates every candidate graph H for d = 3..6. For d = 4, 5, 6 nothing survives; d = 3 keeps the real pentagonal bipyramid.
  - The referee's programs in `referee/` follow a different reduction and cover d = 4..16, with stabilisation for d ≥ 14.

## Reproducing

```
./run_checks.sh                 # python3, standard library only; about 20 s
PYREF=python3 ./run_checks.sh   # also runs the referee's programs (needs networkx)
```

The script writes to `out/` and compares every log with `logs/` (and `referee/logs/`).

| Step | What it does | Log |
|---|---|---|
| construction | cross-polytope + point for 2 ≤ d ≤ 40; Lenz count for even d; the d = 4 pentagon configuration in Q(√5) | `construction.log` |
| test_generators | both graph generators against each other and against OEIS A002905 and A000672 | `test_generators.log` |
| sieve | the Case B enumeration (Table 1 of the paper), the 5 survivors and their closure; Case A control | `sieve.log` |
| sieve_no_zf | the same without the zero forcing bounds: 13 survivors, so those bounds are needed | `sieve_no_zf.log` |
| direct_check_d{3,4,5,6} | all graphs H with q ≤ d+3 on 2d+1 vertices | `direct_check_d*.log` |
| direct_check_d{4,5,6}_no_deletion | the same without the deletion lemma | `direct_check_d*_no_deletion.log` |

## Files

- `paper.tex`, `paper.pdf`: the paper.
- `code/graphs.py`: graph utilities (canonical form, α, Z, Z₊, cover profiles, the generator).
- `code/sieve.py`, `code/direct_check.py`, `code/construction.py`, `code/test_generators.py`: the checks above.
- `logs/`: expected output.
- `referee/`: the referee's programs and logs (see `referee/README.md`).

## How this was produced

This work was produced with AI agents. Claude Opus 5.5, by Anthropic, running in Claude Code, coordinated Claude subagents.
- One agent found the proof and wrote the programs.
- A separate referee agent checked every lemma by hand, redid the reduction by a different route with its own code, and found no error. Its remarks are incorporated in the paper.
- A third agent, reading the result as a reviewer would, re-derived the lemmas and reproduced the finite step with its own reduction and rank certificates.

Fernando Moreno Ruiz decided to publish this and has not checked any of it by hand.

## License

Text: CC BY 4.0. Code: MIT. See `LICENSE`.
