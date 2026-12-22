#!/bin/bash
# Reproduces the computations of the paper and compares them with the expected logs in logs/.
# Requirements: python3 (>= 3.8, standard library only). Output goes to out/. Total time: about 20 s.
# Optional: if PYREF points to a Python interpreter with networkx (e.g. PYREF=python3), the
# referee's independent programs in referee/ are also run and compared with referee/logs/.
set -u
cd "$(dirname "$0")"
NICE="nice -n 15"
PY=${PY:-python3}
mkdir -p out
T0=$SECONDS
step() { local name=$1; shift; local t0=$SECONDS; echo "== $name"; "$@" > "out/$name.log" 2>&1; tail -n 4 "out/$name.log" | sed 's/^/   /'; echo "   ($((SECONDS-t0)) s)"; }

step construction            $NICE $PY code/construction.py
step test_generators         $NICE $PY code/test_generators.py
step sieve                   $NICE $PY code/sieve.py
step sieve_no_zf             $NICE $PY code/sieve.py --no-zf
for d in 3 4 5 6; do
  step direct_check_d$d      $NICE $PY code/direct_check.py $d
done
for d in 4 5 6; do
  step direct_check_d${d}_no_deletion $NICE $PY code/direct_check.py $d --no-deletion
done

if [ -n "${PYREF:-}" ] && "$PYREF" -c "import networkx" 2>/dev/null; then
  echo "== referee programs (in out/referee/)"
  rm -rf out/referee; mkdir -p out/referee; cp referee/*.py out/referee/
  ( cd out/referee
    $NICE "$PYREF" -W ignore enum.py 9 conexos9.pkl > enum.log 2>&1
    $NICE "$PYREF" -W ignore filtro.py 4 5 6 > filtro.log 2>&1
    $NICE "$PYREF" -W ignore filtro2.py 16 > filtro2.log 2>&1
    $NICE "$PYREF" -W ignore cierre.py > cierre.log 2>&1
    $NICE "$PYREF" -W ignore constr.py > constr.log 2>&1 )
  for f in enum filtro filtro2 cierre constr; do
    if diff -q "out/referee/$f.log" "referee/logs/$f.log" >/dev/null; then echo "   referee $f.log: identical"; else echo "   referee $f.log: DIFFERS"; fi
  done
else
  echo "== referee programs skipped (set PYREF to a Python interpreter with networkx to run them)"
fi

echo "== comparison with the expected logs in logs/"
status=0
for f in out/*.log; do
  b=$(basename "$f")
  if [ -f "logs/$b" ]; then
    if diff -q "$f" "logs/$b" >/dev/null; then echo "   $b: identical"; else echo "   $b: DIFFERS"; status=1; fi
  fi
done
echo "total time: $((SECONDS-T0)) s"
exit $status
