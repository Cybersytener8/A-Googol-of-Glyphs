"""Exact checks for the depth-eight construction. Run with assertions on."""
from collections import Counter
from itertools import product
from random import Random
import layout as L

if not __debug__:
    raise RuntimeError('enable assertions')


def cost(g):
    # Independent signed expansion, without the 3g shortcut used by the reader.
    n = abs(g)
    assert n
    mask = 0
    k = 0
    while n:
        if n & 1:
            n -= 2 - (n % 4)
            mask |= 1 << k
        k += 1
        n //= 2
    assert not mask & (mask >> 1)
    return 2*mask.bit_count() - abs(g) % 2


def coarse():
    assert L.height == 7 and L.count == len(L.rules) == len(L.lines)-1
    summaries = {-1: (0, 0, (), Counter())}
    for i, rule in enumerate(L.rules):
        assert len(rule) == 10 and len(L.lines[i+1].split()) == 20
        digits = tuple(sorted(a for a, _ in rule))
        assert len(set(digits)) == 10 and digits[0] == 0 and digits[-1] < 100
        gaps = Counter()
        for j, (a, child) in enumerate(rule):
            assert -1 <= child < i
            start, end, seq, sub = summaries[child]
            h = 100**len(seq)
            if j == 0:
                below, first = seq, a*h + start
            else:
                assert below == seq
                gaps[a*h + start - last] += 1
            last = a*h + end
            gaps.update(sub)
        assert sum(gaps.values()) == 10**(1+len(below))-1
        summaries[i] = first, last, below+(digits,), gaps
    A, B = (summaries[k][2] for k in (L.rx, L.ry))
    assert len(A) == len(B) == 7
    for X, Y in zip(A, B):
        assert sorted(x+y for x in X for y in Y) == list(range(100))
    print('Coarse rules', L.count)
    for r in (L.rx, L.ry):
        gaps = summaries[r][3]
        stats = Counter()
        for g, n in gaps.items():
            assert g
            a = L.correction(g)
            assert -10 <= a <= 10 and cost(100*g+4*a) <= 6
            stats[a] += n
        print('Signed gaps', len(gaps), 'axis steps', sum(gaps.values()))
        print('Correction counts', sorted(stats.items()))


def local():
    # Within a quadrant every positive multiple of four up to 96 works.
    assert max(cost(g) for g in range(4, 97, 4)) <= 6
    assert max(cost(g) for g in range(1, 40)) <= 6
    # For each position collect the entire range of z over all contexts.
    # Shared midline positions on the two halves have the same distance indices.
    ranges = {}
    count = 0
    for a, b in product(range(-10, 11), repeat=2):
        blocks = L.junction(a, b)
        for (i, j), Q in blocks.items():
            assert sorted(Q.values()) == list(range(25))
            # At an outer-edge midpoint both ends belong to one tile
            # on the same side of the same coarse interface.
            for pos in Q:
                if 4 not in pos:
                    continue
                key = (pos, a, i) if pos == (0, 4) else (
                      (pos, b, j) if pos == (4, 0) else (pos,))
                ranges.setdefault(key, []).append(Q[pos])
        for k in range(5):
            for j in (0, 1):
                assert blocks[1, j][0, k]-blocks[0, j][0, k] == a
                assert blocks[j, 1][k, 0]-blocks[j, 0][k, 0] == b
        count += 1
    span = max(max(v)-min(v) for v in ranges.values())
    assert span <= 9
    print('Junctions', count, 'quadrants', 4*count, 'largest midline span', span)
    n = L.N*10
    assert 4*40 + 20 == 180
    internal = 180*L.N**2
    external = 20*L.N*(L.N-1)
    assert internal+external == 2*n*(n-1)
    print('Tile interior', internal, 'across tiles', external, 'total', internal+external)


def smoke():
    rng = Random(1008)
    n = 10*L.N
    points = [(x, y) for x, y in product((0, 4, 5, 9, 10, n-1), repeat=2)]
    points += [(rng.randrange(n), rng.randrange(n)) for _ in range(5000)]
    for x, y in points:
        r = L.rank(x, y)
        assert L.cell(r) == (x, y)
        t = rng.getrandbits(333)
        s = L.encode(x, y, t)
        assert L.decode(s, t) == (x, y)
        for u, v in ((x+1, y), (x, y+1)):
            if max(u, v) < n:
                assert cost(L.rank(u, v)-r) <= 6
                assert (s ^ L.encode(u, v, t)).bit_count() <= 6
    assert L.rank(99, 0) == 25000100 and L.rank(100, 0) == 25030804
    assert (L.encode(99, 0)^L.encode(100, 0)).bit_count() == 6
    print('Round trips', len(points), 'and six-bit example passed')


if __name__ == '__main__':
    coarse()
    local()
    smoke()
