from _heapq import heappush, heappop, heapify
from os import listdir

INF = 1 << 62


def solve(data):
    ints = list(map(int, data.split()))
    if not ints:
        return ""
    out = []
    p = 1
    for _ in range(ints[0]):
        n = ints[p]; m = ints[p + 1]; s = ints[p + 2]; p += 3
        hubs = ints[p:p + s]; p += s
        if m == 0:
            out.append(f"{s} 0")
            continue
        if s == n:
            p += 3 * m
            out.append(f"{n} 0")
            continue
        end = p + 3 * m
        ws = ints[p + 2:end:3]
        maxw = max(ws)
        adj = [[] for _ in range(n)]
        for u, v, w in zip(ints[p:end:3], ints[p + 1:end:3], ws):
            adj[u].append((v << 20) | w)
        p = end

        if maxw == 0:
            seen = bytearray(n)
            stack = list(hubs)
            for h in hubs:
                seen[h] = 1
            count = 0
            while stack:
                u = stack.pop()
                count += 1
                for e in adj[u]:
                    v = e >> 20
                    if not seen[v]:
                        seen[v] = 1
                        stack.append(v)
            out.append(f"{count} 0")
            continue

        dist = [INF] * n
        count = 0
        total = 0
        if maxw <= 2048:
            # Bucket Dijkstra: group nodes by exact distance; the heap only
            # holds distinct distances, so equal-distance relaxations are
            # plain list appends instead of heap pushes.
            for h in hubs:
                dist[h] = 0
            buckets = {0: list(hubs)}
            heap = [0]
            while heap:
                d = heappop(heap)
                nodes = buckets.pop(d, None)
                if nodes is None:
                    continue
                for u in nodes:
                    if dist[u] != d:
                        continue
                    count += 1
                    total += d
                    for e in adj[u]:
                        nd = d + (e & 1048575)
                        v = e >> 20
                        if nd < dist[v]:
                            dist[v] = nd
                            b = buckets.get(nd)
                            if b is None:
                                buckets[nd] = [v]
                                heappush(heap, nd)
                            else:
                                b.append(v)
                if count == n:
                    break
        else:
            # Packed-entry heap Dijkstra: one int per entry, (dist << 13) | node
            # (n <= 5000 < 8192), edges packed as (v << 20) | w (w <= 10^6 < 2^20).
            heap = list(hubs)
            for h in hubs:
                dist[h] = 0
            heapify(heap)
            while heap:
                k = heappop(heap)
                d = k >> 13
                u = k & 8191
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    nd = d + (e & 1048575)
                    v = e >> 20
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd << 13) | v)
        out.append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    try:
        names = [x for x in listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(solve(data))
    else:
        import sys
        sys.stdout.write(solve(sys.stdin.buffer.read()))


main()
