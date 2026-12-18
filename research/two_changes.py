"""Proof companion for Two changes suffice. Python 3.10+, standard library.

Run python3 research/two_changes.py to check constants, local cases, routing
and complete smaller grids. The full routing table is not materialized.
"""
from itertools import product, permutations
from random import Random


def gray(i):
    return i ^ (i >> 1)


def dist(a, b):
    return (a ^ b).bit_count()


def full(perm):
    """Destination by input. Return matchings for a full cube."""
    n = len(perm)
    if n <= 1:
        return []
    if n == 2:
        return [[(0, 1)] if perm[0] else []]
    inv = [0]*n
    for i, x in enumerate(perm):
        inv[x] = i
    color = [-1]*n
    for i in range(n):
        if color[i] != -1:
            continue
        stack = [(i, 0)]
        while stack:
            j, c = stack.pop()
            if color[j] != -1:
                assert color[j] == c
                continue
            color[j] = c
            stack.extend([(j ^ 1, 1-c), (inv[perm[j] ^ 1], 1-c)])
    before = [(i, i+1) for i in range(0, n, 2) if color[i]]
    after = [(i, i+1) for i in range(0, n, 2) if color[inv[i]]]
    sub = [[0]*(n//2) for _ in range(2)]
    for i, x in enumerate(perm):
        sub[color[i]][i//2] = x//2
    middle = [[(2*u+c, 2*v+c) for c, edges in enumerate(pair) for u, v in edges]
              for pair in zip(full(sub[0]), full(sub[1]))]
    return [before, *middle, after]


def prefix(perm):
    """Route on the cube induced by [0, len(perm))."""
    n = len(perm)
    if not n or n & (n-1) == 0:
        return full(perm)
    h = 1 << (n.bit_length()-1)
    p = list(perm)
    rounds = []

    def arrange(partial):
        dest = dict(partial)
        unused = sorted(set(range(h))-set(dest.values()))
        for i in range(h):
            if i not in dest:
                dest[i] = unused.pop()
        rounds.extend(full([dest[i] for i in range(h)]))
        old = p[:h]
        for i, x in enumerate(old):
            p[dest[i]] = x

    def exchange(parents):
        rounds.append([(i, h+i) for i in parents])
        for i in parents:
            p[i], p[i+h] = p[i+h], p[i]

    waiting = [i-h for i in range(h, n) if p[i] >= h]
    free = [i for i in range(h) if p[i] < h]
    arrange(zip(free, waiting))
    exchange(waiting)
    arrange((i, p[i]-h) for i in range(h) if p[i] >= h)
    exchange(range(n-h))
    arrange(enumerate(p[:h]))
    assert p == list(range(n))
    return rounds


def verify_route(perm, steps):
    live = list(range(len(perm)))
    for step in steps:
        seen = set()
        for i, j in step:
            assert dist(i, j) == 1 and i not in seen and j not in seen
            seen.update((i, j))
            live[i], live[j] = live[j], live[i]
    assert all(perm[token] == i for i, token in enumerate(live))


def cap(c, odd, cross):
    # Local triples are (lane, port, r), with actual layer 1-r.
    if not cross or not odd:
        return [(c, odd, 0), (c, 1-odd, 0), (c, 1-odd, 1), (c, odd, 1)]
    if c == 0:
        return [(0, 1, 0), (0, 0, 0), (1, 0, 0), (1, 0, 1)]
    return [(1, 1, 0), (1, 1, 1), (0, 1, 1), (0, 0, 1)]


def prescribed(pattern, B):
    """Explicit small Gray cycle. True blocks must use integers below B*sum(pattern)."""
    q = len(pattern)
    assert q >= 2 and q & (q-1) == 0 and B & (B-1) == 0 and B >= 16
    cutoff, T = sum(pattern), B//4
    # At the near end, link lane 1 of block i to lane 0 of its successor.
    pairs = {(a, b): [] for a, b in product((False, True), repeat=2)}
    for i in range(q):
        pairs[pattern[i], pattern[(i+1) % q]].append(i)
    count = len(pairs[True, False])
    assert count == len(pairs[False, True])
    mate = list(range(q))
    for u in list(range(max(0, cutoff-q//2), min(cutoff, q//2)))[:count]:
        v = u + q//2
        mate[u], mate[v] = v, u
    start = [[None]*q for _ in range(2)]
    for u, v in enumerate(mate):
        i = pairs[u < cutoff, v < cutoff].pop()
        start[1][i], start[0][(i+1) % q] = u, v
    target = [None]*q
    for i in range(q):
        target[start[1][i]] = start[0][i]
    steps = [[] for _ in range(T-2)]
    for size, mask in [(cutoff, 0), (q-cutoff, q-1)]:
        sub = [target[u ^ mask] ^ mask for u in range(size)]
        route = prefix(sub)
        verify_route(sub, route)
        assert len(route) <= T-2
        for step, edges in zip(steps, route):
            step.extend((u ^ mask, v ^ mask) for u, v in edges)
    verify_route(target, steps)
    switches = [{x: y for u, v in edges for x, y in ((u, v), (v, u))} for edges in steps]

    def word(u, c, p, t):
        return u*B + 4*gray(t) + 2*c + p

    def arm(i, lane):
        u = start[lane][i]
        path = [word(u, c, p, 1-r) for c, p, r in cap(lane, u.bit_count() % 2, mate[u] != u)]
        path.reverse()
        for t, switch in enumerate(switches, 2):
            p = (u.bit_count()+t) % 2
            path.append(word(u, lane, p, t))
            u = switch.get(u, u) if lane else u
            path.append(word(u, lane, 1-(u.bit_count()+t) % 2, t))
        assert u == start[0][i] and len(path) == B//2
        return path

    cycle = []
    for i in range(q):
        cycle.extend(arm(i, 0))
        cycle.extend(reversed(arm(i, 1)))
    assert sorted(cycle) == list(range(q*B))
    assert all((word < cutoff*B) == pattern[i//B] for i, word in enumerate(cycle))
    assert all(dist(v, cycle[i-1]) == 1 for i, v in enumerate(cycle))
    return cycle


class Chains:
    def __init__(self, m, n, W, B):
        assert W & (W-1) == B & (B-1) == 0 and W > B >= 16
        self.m, self.n, self.W, self.B = m, n, W, B
        self.q = W//B
        self.d, self.t = divmod(m-W, self.q)
        self.C, self.R = divmod(m*n, W)
        assert m >= W and n % B == self.R % B == 0 and 4*(self.d+1) <= B

    def H(self, i):
        # Number of ones before i. Periodically extended to negative i.
        a, s = divmod(i, self.B)
        return a*self.d + a*self.t//self.q + min(self.d, s//4)

    def bit(self, i):
        return self.H(i+1)-self.H(i)

    def boundary(self, i, j):
        return i+self.H(i+j)-self.H(j)

    def used(self, i, j):
        return j+self.H(i+j)-self.H(i)

    def forward(self, i, j):
        return ((self.bit(j) and not self.bit(i)) or
                (self.bit(j-1) and not self.bit(i-1)))

    def cell(self, x, j):
        lo, hi = 0, self.W
        while hi-lo > 1:
            mid = (lo+hi)//2
            if self.boundary(mid, j) <= x:
                lo = mid
            else:
                hi = mid
        off = x-self.boundary(lo, j) if self.forward(lo, j) else self.boundary(lo+1, j)-1-x
        return lo, self.used(lo, j)+off


def small_grid(g):
    M, N, W, B = g.m, g.n, g.W, g.B
    pat = [g.used(i, N) == g.C+1 for i in range(0, W, B)]
    low = prescribed(pat, B)
    assert sum(pat)*B == g.R
    seen = bytearray(M*N)
    hist = [0, 0, 0]
    for j in range(N):
        row = []
        for i in range(W):
            lo, hi = g.boundary(i, j), g.boundary(i+1, j)
            assert hi-lo in (1, 2)
            slots = list(range(g.used(i, j), g.used(i, j+1)))
            if len(slots) == 2 and not g.forward(i, j):
                slots.reverse()
            assert len(slots) == hi-lo
            for k in slots:
                label = W*(gray(k) ^ (g.C >> 1))+low[i]
                assert not seen[label]
                seen[label] = 1
                x = len(row)
                if x:
                    hist[dist(label, row[-1])] += 1
                if j:
                    hist[dist(label, prev[x])] += 1
                row.append(label)
        assert len(row) == M
        prev = row
    assert all(seen) and sum(hist) == 2*M*N-M-N and not hist[0]
    print('Exhaustive', M, 'x', N, 'costs 1 and 2:', hist[1:])


def local_check():
    """Independent row construction. Ignore correlations except spacing."""
    triples = [v for v in product((0, 1), repeat=3) if sum(v) <= 1]
    total = 0
    # chain offsets -1,0,+1. s=i+j. d[s-1..s+2] has at most one 1.
    for chain, row, diag in product(triples, triples, product((0, 1), repeat=4)):
        if sum(diag) > 1:
            continue
        # Origin B_i(j)=0, E_i(j)=0. Adjacent offsets by first differences.
        base = [-(1+diag[0]), 0, 1+diag[1]]
        used = [chain[0]-diag[0], 0, diag[1]-chain[1]]
        cells = {}
        for r in range(2):
            for a in range(3):
                width = 1+diag[a+r]
                left = base[a]+r*(diag[a]-row[1])
                k = used[a]+r*(1+diag[a])
                straight = (row[r+1] and not chain[a]) or (row[r] and a > 0 and not chain[a-1])
                # For a=0 the unknown bit at i-2 only matters when row[r]=1.
                # The central vertical edge can reach a=0 only when row[1]=0.
                for t in range(width):
                    cell = (left+t, r)
                    assert cell not in cells
                    cells[cell] = a, k+(t if straight else width-1-t)
        for x in range(1+diag[1]):
            a, k = cells[x, 0]
            for z in [(x+1, 0), (x, 1)]:
                b, l = cells[z]
                assert abs(a-b)+abs(k-l) <= 2
                total += 1
    print('Local horizontal and vertical checks:', total)


def large(g):
    assert g.B//4-2 >= 6*(g.q.bit_length()-1)+2
    assert g.H(g.W) == g.m-g.W
    assert g.R//g.B == ((g.n//g.B)*g.t) % g.q
    print('W, B, q, d, t, C, R:', g.W, g.B, g.q, g.d, g.t, g.C, g.R)
    rng = Random(336)
    counts = [0, 0, 0]
    for _ in range(300):
        i = rng.randrange(g.W)
        j = rng.randrange(g.n-1)
        h = i//g.B*g.B
        assert g.used(i, g.n) == g.used(h, g.n) == g.used(h+g.B-1, g.n)
        assert g.used(i, g.n) in (g.C, g.C+1)
        for x in range(g.boundary(i, j), g.boundary(i+1, j)):
            a, k = g.cell(x, j)
            assert a == i and 0 <= k < g.used(i, g.n)
            for xx, yy in [(x+1, j), (x, j+1)]:
                if xx >= g.m:
                    continue
                b, l = g.cell(xx, yy)
                cost = abs(a-b)+dist(gray(k), gray(l))
                assert abs(a-b) <= 1 and 1 <= cost <= 2
                counts[cost] += 1
    print('Large chain probes (no Gray table), costs 1 and 2:', counts[1:])


def check():
    if not __debug__:
        raise RuntimeError('enable assertions')
    N, m = 10**101, 10**50
    for k in range(101, 336):
        t = 1 << k
        assert (t*(N//(2*t)) + max(0, N%(2*t)-t)) % m
    assert (3*235 - 4 + 3)//4 == 176
    assert (2**39 + 2**50)*10**15 < 910*2**90
    print('Checked 235 forced bits, the 176-edge bound arithmetic and tile fraction.')
    local_check()
    rng = Random(101)
    for n in range(1, 9):
        for p in permutations(range(n)):
            verify_route(p, prefix(p))
    print('All 46233 permutations of size 1 to 8 passed.')
    for n in (2, 4, 8):
        for pattern in product((False, True), repeat=n):
            prescribed(pattern, 64)
    for q in (16, 32, 64, 128):
        for _ in range(12):
            prescribed([rng.randrange(2) for _ in range(q)], 256)
    print('276 exhaustive and 48 sampled block patterns passed.')
    for params in [(137, 64, 128, 32), (273, 128, 256, 64),
                   (551, 192, 512, 64), (1095, 128, 1024, 128)]:
        small_grid(Chains(*params))
    large(Chains(10**50, 10**51, 2**166, 2**51))
    large(Chains(5**50, 5**51 * 2**12, 2**116, 2**12))
    assert (10**50-1).bit_length()+(10**51-1).bit_length() == 337
    assert (10**101-1).bit_length() == 336
    print('All checks passed.')


if __name__ == '__main__':
    check()
