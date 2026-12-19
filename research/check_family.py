"""Reproduce Note 05 with Python 3.10+. No third-party dependencies."""
from math import gcd
from random import Random

from rectangle_family import FamilyGrid, RotationOrder, UnitGrid, layout


def unit():
    count = 0
    for m in range(1, 34):
        for n in range(1, 34):
            if m & (m-1) and n & (n-1):
                continue
            grid = UnitGrid(m, n)
            for rank in range(m*n):
                x, y = grid.decode(rank)
                assert grid.encode(x, y) == rank
                for u, v in [(x+1, y), (x, y+1)]:
                    if u < m and v < n:
                        assert (rank ^ grid.encode(u, v)).bit_count() == 1
            count += 1
    print('Unit-cost products (including singleton):', count)


def schedules():
    count = cases = cycles = max_flips = max_pieces = 0
    for a in range(1, 8):
        q = 1 << a
        for t in range(q):
            for K in range(0, q, gcd(t, q)):
                B = 1 << (4*(37*a+2)-1).bit_length()
                order = RotationOrder(a, B, t, K)
                max_flips = max(max_flips, max(map(len, order.programs)))
                max_pieces = max(max_pieces, len(order.parts))
                assert order.rounds <= 37*a
                # Apply each reversal literally to an array, without route().
                maps = []
                for length, flips in zip([K, q-K], order.programs):
                    row = list(range(length))
                    for z in flips:
                        assert 0 <= z <= length
                        row[:z] = reversed(row[:z])
                    maps.append(row)
                outgoing = [order.outgoing(p) for p in range(q)]
                assert sorted(outgoing) == list(range(q))
                for p, u in enumerate(outgoing):
                    assert order.block(u) == p
                    assert (u < K) == (p*t % q >= q-K)
                    v = order.mate(outgoing[p-1])
                    assert (v ^ outgoing[p-1]).bit_count() <= 1
                    assert (v < K) == (u < K)
                    assert maps[int(u >= K)][v if u < K else q-1-v] == (u if u < K else q-1-u)
                    count += 1
                cases += 1
                if a <= 3:
                    seen = bytearray(q*B)
                    prev = order.name(q*B-1)
                    for i in range(q*B):
                        name = order.name(i)
                        assert order.index(name) == i and not seen[name]
                        seen[name] = 1
                        assert (name ^ prev).bit_count() == 1
                        assert (name < K*B) == (i//B*t % q >= q-K)
                        prev = name
                    cycles += 1
    print('Schedules, addresses, complete cycles:', cases, count, cycles)
    print('Observed maxima, pieces and reversals:', max_pieces, max_flips)


def rectangle(m, n, B):
    grid = FamilyGrid(m, n, B)
    o = grid.order
    assert B//4-2 >= 37*o.a
    seen = bytearray(m*n)
    counts = [0]*3
    for y in range(n):
        row = []
        for x in range(m):
            v = grid.encode(x, y)
            assert not seen[v] and 0 <= v < m*n
            seen[v] = 1
            assert grid.decode(v) == (x, y)
            if x:
                counts[(row[-1] ^ v).bit_count()] += 1
            if y:
                counts[(prev[x] ^ v).bit_count()] += 1
            row.append(v)
        prev = row
    assert all(seen) and not counts[0] and counts[2] and sum(counts) == 2*m*n-m-n
    print('Full grid, m n B t K and costs 1, 2:', m, n, B, o.t, o.K, counts[1:])


def powers():
    def certificate(x, k):
        w = x.bit_length()-1
        # W/B = 2^(w-k). ceil((x-W)/(W/B)) via shifts.
        blocks = ((x-(1 << w)-1) >> (w-k))+1
        return 3*blocks <= 1 << k and 37*(w-k)+2 <= 1 << (k-2)

    num = 0
    m = 10**13
    for k in range(13, 10001):
        num += certificate(m, k) or certificate(10*m, k)
        if k in [50, 100, 1000, 10000]:
            print('k through', k, 'covered', num, 'of', k-12)
        m *= 10
    assert num == 7360


def large():
    rng = Random(20261218)
    for m, n in [(10**50, 10**51), (10**53, 10**54), (10**31, 10**32)]:
        try:
            grid = layout(m, n)
        except ValueError:
            grid = layout(n, m)
        order = grid.order
        assert order.B//4-2 >= 37*order.a
        q, B = order.Q, order.B
        starts = {0, q-1}
        for x, y, length in order.parts:
            for u in (x, y, x+length-1, y+length-1):
                starts.add(order.block(u))
        for p in starts:
            for h in [0, 1, 2, 3, 4, B//2-1, B//2, B-4, B-1, B-5, B-2*order.rounds-3]:
                i = p*B+h
                v = order.name(i)
                assert order.index(v) == i
                assert (v ^ order.name((i+1) % grid.W)).bit_count() == 1
                assert (v < order.K*B) == (p*order.t % q >= q-order.K)
        for r in [0, 1, m*n-1] + [rng.randrange(m*n) for _ in range(100)]:
            x, y = grid.decode(r)
            assert grid.encode(x, y) == r
            for xx, yy in [(x+1, y), (x, y+1)]:
                if xx < grid.width and yy < grid.height:
                    assert (r ^ grid.encode(xx, yy)).bit_count() in (1, 2)
        print('Large grid:', grid.width, grid.height, 'passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    unit()
    schedules()
    powers()
    large()
    for args in [(681, 768, 256), (680, 768, 256), (1362, 1536, 512), (1363, 1536, 512), (2719, 1536, 512)]:
        rectangle(*args)
