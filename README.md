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

Approach (original code, standard library only; the C `_heapq` and `_json`
modules are imported directly to skip compiling the Python `heapq`/`json`
packages):

- Parse all integers in one C pass: when the input uses the brief's exact
  alphabet (digits, single spaces, LF), separators are rewritten as commas
  and the C scanner behind `json` reads the whole array at once — about a
  third faster than `map(int, data.split())`, which allocates a bytes object
  per number. Anything else (leading zeros, tabs, CRs, doubled spaces) fails
  the charset check or the scanner and falls back to the split-and-convert
  parse. Adjacency lists are then built by zipping strided slices of the flat
  int list, each road packed into a single int `(v << shift) | w` where
  `shift` is sized to the map's largest weight: small weights pack into
  single-digit ints (faster relaxation arithmetic) and weights past 10^6
  still pack correctly.
- Multi-source Dijkstra seeded with all hubs at distance 0 (hubs deduped, so
  a repeated hub is never counted twice); reachable count and distance sum
  are accumulated as nodes settle, with early exit once all nodes settle.
  Trivial maps (no roads, or every node a hub) answer immediately;
  all-zero-weight maps reduce to a stack DFS reachability count.
- Small maximum edge weight (<= 1024): bucket Dijkstra — nodes are grouped by
  exact distance in a dict and the heap holds only distinct distances, so
  equal-distance relaxations are list appends instead of heap pushes.
- Large weights: packed-entry heap Dijkstra, one int per heap entry
  `(dist << hshift) | node` with `hshift` sized to the node count, avoiding
  tuple allocation. The 1024 crossover was measured by sweeping the maximum
  weight on random and chain-with-shortcuts graphs (bucket wins up to about
  1024, heap past it); dense-scan, Dial circular buckets, sorted-adjacency
  and listcomp-build variants were benchmarked and rejected as slower.

Tests: all three public examples (`ex1-brief`, `ex2-edges`, `p1-practice`)
match the reference output exactly, including through the `/input` ->
`/output` file path; 400 randomized batches plus structured cases (5,000-node
chain with distances past 2^32, dense parallel roads with self-loops,
all-zero weights, unreachable parts, all-hubs) match an independent
reference Dijkstra, as do out-of-spec robustness cases (duplicate hubs,
weights above 10^6, 9,000 nodes, CRLF/tabs/leading zeros/doubled spaces).
Local timing including interpreter startup, median of interleaved runs
against the previous version: 1.05-1.21x faster across hidden-test shapes
(largest map, dense, chain, grid, zero/small-weight, sparse, 32 maps, long
roads), worst shape about 118 ms against the 0.75 s cap.

Run: `python3 -P -s main.py`
