"""Random access for the ten-googol problem. Only Python integers are used.

python3 research/ten_googols.py encode X Y
python3 research/ten_googols.py decode RANK
python3 research/ten_googols.py check
"""
import argparse
from dataclasses import dataclass
from random import Random


def gray(t):
    return t ^ (t >> 1)


def ungray(code):
    t = 0
    while code:
        t ^= code
        code >>= 1
    return t


def distance(a, b):
    return (a ^ b).bit_count()


def locate(end, value, boundary):
    """Largest i with boundary(i) <= value. Repeated boundaries skip empty runs."""
    lo, hi = 0, end
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if boundary(mid) <= value:
            lo = mid
        else:
            hi = mid
    return lo


@dataclass(frozen=True)
class Layout:
    """The proof covers the default grid. Other sizes are for experiments."""

    m: int = 10**50
    n: int = 10**51
    bits: int = 166

    def __post_init__(self):
        if self.bits < 1 or self.m <= 0 or self.n <= 0:
            raise ValueError('invalid dimensions')
        w = 1 << self.bits
        c, r = divmod(self.m * self.n, w)
        if not self.n < c or 2 * (c + 1) >= 3 * self.n:
            raise ValueError('this layout requires n < C < C+1 < 1.5n')
        object.__setattr__(self, 'w', w)
        object.__setattr__(self, 'c', c)
        object.__setattr__(self, 'r', r)

    def length(self, i):
        return self.c + (i < self.r)

    def p(self, i, j):
        return j * (i * self.c + min(i, self.r)) // self.n

    def boundary(self, i, j):
        return self.p(i, j + 1) - self.p(i, j)

    def used(self, i, j):
        return self.p(i + 1, j) - self.p(i, j)

    def chain(self, x, y):
        if not (0 <= x < self.m and 0 <= y < self.n):
            raise ValueError('cell outside the grid')
        i = locate(self.w, x, lambda a: self.boundary(a, y))
        return i, self.p(i + 1, y + 1) - self.p(i, y) - 1 - x

    def swap(self, i, k):
        if i & 1 and (k ^ 1) < self.length(i):
            return k ^ 1
        return k

    def label(self, i, k):
        low = gray(i) ^ (self.r >> 1)
        high = gray(self.swap(i, k)) ^ (self.c >> 1)
        return (high << self.bits) | low

    def encode(self, x, y):
        return self.label(*self.chain(x, y))

    def decode(self, rank):
        if not 0 <= rank < self.m * self.n:
            raise ValueError('rank outside the label set')
        i = ungray((rank % self.w) ^ (self.r >> 1))
        k = self.swap(i, ungray((rank >> self.bits) ^ (self.c >> 1)))
        y = locate(self.n, k, lambda j: self.used(i, j))
        return self.p(i + 1, y + 1) - self.p(i, y) - 1 - k, y


def check():
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    a = Layout()
    assert (a.m * a.n).bit_length() == 336
    assert [d.bit_length() for d in (a.m, a.n)] == [167, 170]
    assert a.c % 2 == 1 and a.r % 2 == 0 and 2 <= a.r <= a.w - 2
    rem = a.r * (a.c + 1) % a.n
    assert 100 * rem > 99 * a.n and 100 * a.c > 106 * a.n
    assert 100 * (a.c + 1) < 107 * a.n
    assert a.p(a.w, a.n) == 10**101
    for cutoff in range(1, 130):
        assert sorted(gray(t) ^ (cutoff >> 1) for t in range(cutoff + 1)) == list(range(cutoff + 1))
    for k in range(256):
        assert distance(gray(k), gray(k + 1)) == 1
        for gap in (2, 3):
            assert distance(gray(k) ^ 1, gray(k + gap)) <= 2
    print('Exact constants, cutoffs and Gray identities checked.')
    # The three edges force a triangle for the restricted product family.
    for x, y, left, right in [
        (1, 5, (1, 5), (2, 6)), (2, 3, (2, 3), (3, 4)), (2, 7, (1, 7), (3, 8))
    ]:
        assert a.chain(x, y) == left and a.chain(x+1, y) == right
        assert left[1]//2 != right[1]//2
    assert a.chain(5, 1) == (5, 1) and a.chain(5, 2) == (4, 2)
    assert a.encode(5, 1) ^ a.encode(5, 2) == 1 + 3*a.w
    print('Verified the three obstruction edges and the distance-three witness.')
    # Compare random access against independent enumeration by chain and row.
    for grid in [Layout(9, 32, 3), Layout(17, 163, 4), Layout(33, 330, 5),
                 Layout(67, 671, 6), Layout(137, 1400, 7)]:
        exhaustive(grid)
    probe(a)


def exhaustive(a):
    by_cell = {}
    for i in range(a.w):
        k = 0
        for y in range(a.n):
            left, right = a.boundary(i, y), a.boundary(i + 1, y)
            assert left <= right
            for x in reversed(range(left, right)):
                assert a.chain(x, y) == (i, k)
                by_cell[x, y] = a.label(i, k)
                k += 1
        assert k == a.length(i)
    assert sorted(by_cell.values()) == list(range(a.m * a.n))
    counts = [0] * 4
    for (x, y), r in by_cell.items():
        assert a.decode(r) == (x, y)
        for z in [(x + 1, y), (x, y + 1)]:
            if z in by_cell:
                d = distance(r, by_cell[z])
                assert 1 <= d <= 3
                counts[d] += 1
    assert sum(counts) == 2 * a.m * a.n - a.m - a.n
    print(a.m, 'x', a.n, 'edge counts at distances 1, 2, 3:', counts[1:])


def probe(a):
    rng = Random(42)
    cells = {(rng.randrange(a.m), rng.randrange(a.n)) for _ in range(1400)}
    for y in [0, 1, 2, a.n//2, a.n-3, a.n-2, a.n-1] + [rng.randrange(a.n) for _ in range(80)]:
        for i in [0, 1, a.r-1, a.r, a.r+1, a.w-1, a.w]:
            b = a.boundary(i, y)
            cells.update((x, y) for x in range(b-2, b+2) if 0 <= x < a.m)
    for rank in [0, 1, a.w - 1, a.c*a.w-1, a.c*a.w, a.m*a.n-1] + [
            rng.randrange(a.m*a.n) for _ in range(300)]:
        cell = a.decode(rank)
        assert a.encode(*cell) == rank
        cells.add(cell)
    counts = [0] * 4
    for x, y in sorted(cells):
        r = a.encode(x, y)
        assert 0 <= r < a.m*a.n and a.decode(r) == (x, y)
        for u, v in [(x+1, y), (x, y+1)]:
            if u < a.m and v < a.n:
                d = distance(r, a.encode(u, v))
                assert 1 <= d <= 3
                if d == 3 and counts[d] == 0:
                    print('Distance-three example:', (x, y), (u, v))
                counts[d] += 1
    print('Full-size deterministic probes (not an estimate):', counts[1:])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    enc = commands.add_parser('encode')
    enc.add_argument('x', type=int)
    enc.add_argument('y', type=int)
    commands.add_parser('decode').add_argument('rank', type=int)
    commands.add_parser('check')
    args = parser.parse_args()
    if args.command == 'check':
        check()
    elif args.command == 'encode':
        print(Layout().encode(args.x, args.y))
    else:
        print(*Layout().decode(args.rank))
