# 32 Road Networks: Fastest Python Shortest Paths

[![u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![Rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/gdd-sys/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![Reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/gdd-sys/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Bounty: https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5

`main.py` reads the single `/input/<id>.in` file (T maps, each `N M S`, S hub
indices, then M directed roads `u v w`) and writes one line per map to
`/output/<id>.out`: the number of nodes reachable from the nearest hub and the
sum of their shortest distances. With no `/input` file it falls back to
stdin/stdout for local checks.

Approach (original code, standard library only, imports the C `_heapq`
directly to skip compiling the Python `heapq` module):

- Parse all integers in one C-speed pass (`list(map(int, data.split()))`) and
  build adjacency lists with edges packed into single ints `(v << 20) | w`,
  slicing the flat int list with strides instead of index arithmetic.
- Multi-source Dijkstra seeded with all hubs at distance 0; reachable count
  and distance sum are accumulated as nodes settle, with early exit once all
  nodes are settled. Trivial maps (no roads, or every node a hub) answer
  immediately; all-zero-weight maps reduce to a stack DFS reachability count.
- Small maximum edge weight (<= 2048): bucket Dijkstra — nodes are grouped by
  exact distance in a dict and the heap holds only distinct distances, so
  equal-distance relaxations are list appends instead of heap pushes.
- Large weights: packed-entry heap Dijkstra, one int per heap entry
  `(dist << 13) | node`, avoiding tuple allocation.
  The crossover and the parse/build choices were picked by benchmarking
  heap vs. bucket vs. dense-scan vs. sorted-edge variants on random, dense,
  grid, chain-with-shortcuts, sparse and zero/small-weight graphs.

Tests: all three public examples (`ex1-brief`, `ex2-edges`, `p1-practice`)
match the reference output exactly, including through the `/input` ->
`/output` file path; 300 randomized batches plus hand-built edge cases
(single node, no roads, all hubs, self-loops, zero weights, parallel roads,
unreachable nodes, weights up to 10^6) match an independent reference
Dijkstra. Local timing including interpreter startup: roughly 140-190 ms for
hidden-test-scale inputs (~80,000 roads: random large-weight, small-weight,
dense 300-node, and 32-map shapes), well under the 0.75 s cap.

Run: `python3 -P -s main.py`
