"""Reflected tiles for the ten-googol grid. Run with Python 3.10+."""
import argparse
from dataclasses import dataclass
from random import Random

from ten_googols import Layout, distance, gray, ungray


def fold(x, bits):
    block, pos = divmod(x, 1 << bits)
    return block, gray(pos ^ (((1 << bits) - 1) if block & 1 else 0))


def unfold(block, code, bits):
    pos = ungray(code) ^ (((1 << bits) - 1) if block & 1 else 0)
    return (block << bits) + pos


@dataclass(frozen=True)
class Tiled:
    coarse: Layout = Layout(5**50, 5**51, 116)
    a: int = 50
    b: int = 51

    @property
    def m(self):
        return self.coarse.m << self.a

    @property
    def n(self):
        return self.coarse.n << self.b

    def encode(self, x, y):
        i, u = fold(x, self.a)
        j, v = fold(y, self.b)
        return ((self.coarse.encode(i, j) << self.b) | v) << self.a | u

    def decode(self, r):
        hi, u = divmod(r, 1 << self.a)
        rank, v = divmod(hi, 1 << self.b)
        i, j = self.coarse.decode(rank)
        return unfold(i, u, self.a), unfold(j, v, self.b)

    def counts(self):
        return (2*self.m*self.n - self.m - self.n,
                (self.coarse.m - 1)*self.n + (self.coarse.n - 1)*self.m)


def weight(n, bit):
    p = 1 << bit
    cycles, remainder = divmod(n, 2*p)
    return cycles*p + max(0, remainder-p)


def assumptions(g):
    assert 106*g.n < 100*g.c < 100*(g.c + 1) < 107*g.n
    assert g.c % 2 == 1 and 2 <= g.r <= g.w - 2
    assert 100*(g.r*(g.c + 1) % g.n) < 21*g.n


def exhaustive(t):
    assumptions(t.coarse)
    labels = [[t.encode(x, y) for x in range(t.m)] for y in range(t.n)]
    assert sorted(v for row in labels for v in row) == list(range(t.m*t.n))
    hist = [0]*4
    seams = 0
    for y, row in enumerate(labels):
        for x, v in enumerate(row):
            assert t.decode(v) == (x, y)
            for u, w in ((x+1, y), (x, y+1)):
                if u >= t.m or w >= t.n:
                    continue
                d = distance(v, labels[w][u])
                seam = (x >> t.a, y >> t.b) != (u >> t.a, w >> t.b)
                if seam:
                    seams += 1
                    assert d == distance(t.coarse.encode(x >> t.a, y >> t.b),
                                         t.coarse.encode(u >> t.a, w >> t.b))
                else:
                    assert d == 1
                assert 1 <= d <= 3
                hist[d] += 1
    assert (sum(hist), seams) == t.counts()
    print('Exhaustive', t.m, 'x', t.n, 'edges at 1, 2, 3:', hist[1:])


def check():
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    t = Tiled()
    g = t.coarse
    assumptions(g)
    assert (t.m, t.n) == (10**50, 10**51)
    assert (g.m*g.n).bit_length() == 235
    e, s = t.counts()
    assert 2**52*s < 3*e and 1501199875790165*s < e
    print('Total edges:', e, '\nTile seams:', s, '\nFloor(E/S):', e//s)
    for end in range(1, 100):
        for k in range(8):
            assert weight(end, k) == sum((i >> k) & 1 for i in range(end))
    forced = [k for k in range(336) if weight(t.m*t.n, k) % t.m]
    assert forced == list(range(101, 336))
    print('Forced bits:', len(forced), 'Minimum two-bit edges if D=2:', (2*len(forced)+2)//3)
    x, y = 5 << t.a, 2 << t.b
    assert t.encode(x, y-1) ^ t.encode(x, y) == (1 + 3*g.w) << (t.a+t.b)
    print('Three-bit witness:', (x, y-1), (x, y))
    for args in [(17, 131, 4, 1, 1), (17, 131, 4, 2, 3), (273, 129, 8, 1, 1)]:
        exhaustive(Tiled(Layout(*args[:3]), *args[3:]))
    rng = Random(101)
    for rank in [0, 1, 2**101-1, 2**101, 10**101-1] + [rng.randrange(10**101) for _ in range(250)]:
        assert t.encode(*t.decode(rank)) == rank
    hist = [0]*4
    skips = [0, 0]
    for j in [0, 1, 2, g.n-2, g.n-1] + [rng.randrange(g.n) for _ in range(300)]:
        for h in (g.r-1, g.r, rng.randrange(1, g.w)):
            i = g.boundary(h, j)
            if h in (g.r-1, g.r) and i == g.boundary(h+1, j):
                skips[h-g.r+1] += 1
                assert abs(g.used(h+1, j+1)-1-g.used(h-1, j)) <= 1
            if not 0 < i < g.m:
                continue
            x, y = i << t.a, j << t.b
            for p, q in [((x-1, y), (x, y)), ((x, y), (x+1, y)), ((x, y), (x, y+1)),
                         ((x, max(y-1, 0)), (x, y))]:
                if p == q:
                    continue
                r, s = t.encode(*p), t.encode(*q)
                assert t.decode(r) == p and t.decode(s) == q
                d = distance(r, s)
                assert 1 <= d <= 3
                hist[d] += 1
    assert min(skips) > 0
    print('Probes by distance (deliberately biased):', hist[1:], 'skips at R-1, R:', skips)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    xy = commands.add_parser('encode')
    xy.add_argument('x', type=int)
    xy.add_argument('y', type=int)
    commands.add_parser('decode').add_argument('rank', type=int)
    commands.add_parser('check')
    args = parser.parse_args()
    if args.command == 'check':
        check()
    elif args.command == 'encode':
        print(Tiled().encode(args.x, args.y))
    else:
        print(*Tiled().decode(args.rank))
