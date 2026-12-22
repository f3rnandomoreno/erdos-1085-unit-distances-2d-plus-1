# Cross-check of the two connected-graph generators (graphs.py and direct_check.py) and of the
# counts against OEIS A002905 (connected graphs by number of edges) and A000672 (trees with
# maximum degree <= 3).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import graphs, direct_check
A = graphs.gen_connected(10, 9, 3)
B = [(n, E) for n, E in direct_check.connected_graphs(9)
     if n <= 10 and max([sum(1 for x in E if v in x) for v in range(n)] + [0]) <= 3]
ca = Counter((n, len(E)) for n, E in A); cb = Counter((n, len(E)) for n, E in B)
print("max degree <= 3, n <= 10, e <= 9: generator 1:", len(A), " generator 2:", len(B),
      " equal counts by (n, e):", ca == cb)
C = direct_check.connected_graphs(9)
print("connected graphs by edges (e = 0..9):", [sum(1 for n, E in C if len(E) == e) for e in range(10)])
print("OEIS A002905                        : [1, 1, 1, 3, 5, 12, 30, 79, 227, 710]")
T = Counter(n for n, E in A if len(E) == n - 1)
print("trees with max degree <= 3, n = 1..10:", [T[n] for n in range(1, 11)])
print("OEIS A000672                        : [1, 1, 1, 2, 2, 4, 6, 11, 18, 37]")
