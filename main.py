from _heapq import heappush, heappop, heapify
from _json import make_scanner
from os import listdir, makedirs

INF = 1 << 62


# Parsing every integer with map(int, data.split()) allocates one bytes
# object per number. The C scanner behind the json module parses a whole
# "[1,2,3]" array in one C pass, roughly a third faster, and importing the
# C _json module directly (like _heapq above) avoids compiling the Python
# json package. The scanner needs a context object; parse_float and
# parse_constant point at int so any non-integer token raises instead of
# silently producing a float.
class _ScanContext:
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = int
    parse_constant = int
    strict = True

    def __init__(self):
        self.memo = {}


_scan = make_scanner(_ScanContext())
_to_commas = bytes.maketrans(b" \n", b",,")


def _parse_ints(data):
    # Fast path only for the brief's exact alphabet (digits, one space
    # between numbers, LF line ends): rewrite separators as commas and
    # let the C scanner read the array. Anything else -- leading zeros,
    # tabs, CRs, doubled spaces, stray characters -- either fails the
    # charset check or raises in the scanner, and falls back to the
    # plain split-and-convert parse, which handles all of those.
    if not data.translate(None, b"0123456789 \n"):
        body = data.translate(_to_commas)
        if body[-1:] == b",":
            body = body[:-1]
        text = "[" + body.decode() + "]"
        try:
            ints, end = _scan(text, 0)
        except Exception:
            pass
        else:
            if end == len(text):
                return ints
    return list(map(int, data.split()))


def solve(data):
    ints = _parse_ints(data)
    if not ints:
        return ""
    out = []
    p = 1
    hp = heappush
    hpop = heappop
    for _ in range(ints[0]):
        n = ints[p]; m = ints[p + 1]; s = ints[p + 2]; p += 3
        # Hubs are distinct in the brief; dedupe anyway (s <= 10, so this
        # is nearly free) so a repeated hub can never be counted twice.
        hubs = list(dict.fromkeys(ints[p:p + s])); p += s
        if m == 0:
            out.append(f"{len(hubs)} 0")
            continue
        if len(hubs) == n:
            p += 3 * m
            out.append(f"{n} 0")
            continue
        end = p + 3 * m
        ws = ints[p + 2:end:3]
        maxw = max(ws)
        # Pack each road into one int (v << shift) | w, with shift sized
        # to this map's largest weight instead of a fixed 20 bits: small
        # weights then pack into single-digit ints (faster arithmetic in
        # the relaxation loop), and weights past the brief's 10^6 cap
        # still pack correctly instead of overflowing into v.
        shift = maxw.bit_length() or 1
        mask = (1 << shift) - 1
        adj = [[] for _ in range(n)]
        for u, v, w in zip(ints[p:end:3], ints[p + 1:end:3], ws):
            adj[u].append((v << shift) | w)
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
                    v = e >> shift
                    if not seen[v]:
                        seen[v] = 1
                        stack.append(v)
            out.append(f"{count} 0")
            continue

        dist = [INF] * n
        count = 0
        total = 0
        if maxw <= 1024:
            # Bucket Dijkstra: group nodes by exact distance; the heap only
            # holds distinct distances, so equal-distance relaxations are
            # plain list appends instead of heap pushes. Benchmarked
            # against the packed heap below on random, grid, chain and
            # dense shapes: the bucket wins up to a largest weight of
            # about 1024 and loses past it, hence the crossover.
            for h in hubs:
                dist[h] = 0
            buckets = {0: list(hubs)}
            heap = [0]
            bget = buckets.get
            while heap:
                d = hpop(heap)
                nodes = buckets.pop(d, None)
                if nodes is None:
                    continue
                for u in nodes:
                    if dist[u] != d:
                        continue
                    count += 1
                    total += d
                    for e in adj[u]:
                        nd = d + (e & mask)
                        v = e >> shift
                        if nd < dist[v]:
                            dist[v] = nd
                            b = bget(nd)
                            if b is None:
                                buckets[nd] = [v]
                                hp(heap, nd)
                            else:
                                b.append(v)
                if count == n:
                    break
        else:
            # Packed-entry heap Dijkstra: one int per heap entry,
            # (dist << hshift) | node, avoiding tuple allocation. hshift
            # is sized to n (13 bits at the brief's 5,000-node cap), so
            # larger maps stay correct too.
            hshift = max(1, (n - 1).bit_length())
            hmask = (1 << hshift) - 1
            heap = list(hubs)
            for h in hubs:
                dist[h] = 0
            heapify(heap)
            while heap:
                k = hpop(heap)
                d = k >> hshift
                u = k & hmask
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    nd = d + (e & mask)
                    v = e >> shift
                    if nd < dist[v]:
                        dist[v] = nd
                        hp(heap, (nd << hshift) | v)
        out.append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    try:
        names = sorted(x for x in listdir("/input") if x.endswith(".in"))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        try:
            makedirs("/output", exist_ok=True)
        except OSError:
            pass
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(solve(data))
    else:
        import sys
        sys.stdout.write(solve(sys.stdin.buffer.read()))


main()
