"""Checks for Note 07. Run with Python 3.10+ and assertions enabled."""
from random import Random
from strip_grid import StripGrid, decimal_grid, gray


def small_stops():
    count = 0
    for X in range(2, 12):
        for Y in range(1, 13):
            for r in range(1, 8):
                try:
                    g = StripGrid(X, Y, 16, 1, stop_bits=r)
                except ValueError:
                    continue
                count += 1
                for x in range(g.width):
                    for y in range(g.height):
                        w = g.encode(x, y)
                        assert g.decode(w) == (x, y)
                        if x:
                            assert (w ^ g.encode(x-1, y)).bit_count() in (1, 2)
                        if y:
                            assert (w ^ g.encode(x, y-1)).bit_count() in (1, 2)
    assert count == 177
    print('Complete early-stop grids:', count)


def two():
    g = decimal_grid(2)
    seen = bytearray(100000)
    counts = [0, 0, 0]
    for y in range(g.height):
        p, t = divmod(y, 8)
        for x in range(g.width):
            q, z = divmod(x, 4)
            a, s = divmod(25*p+q, 32)
            if a == 97:
                low = gray(s)
                for j in range(3):
                    if s < 4 << j:
                        low ^= gray(t) & (1 << j)
            else:
                low = gray((s-t) % 32)
            h = ((gray(a) ^ 48) << 5) | (low ^ 10)
            w = g.encode(x, y)
            assert w == 32*h + 4*gray(t) + (gray(x) & 3)
            assert not seen[w] and g.decode(w) == (x, y)
            seen[w] = 1
            if x:
                counts[(w ^ g.encode(x-1, y)).bit_count()] += 1
            if y:
                counts[(w ^ g.encode(x, y-1)).bit_count()] += 1
    assert all(seen) and counts == [0, 101348, 97552]
    print('k=2, one-bit and two-bit edges:', *counts[1:])


def five():
    g = decimal_grid(5)
    R, Y, B = g.R, g.Y, g.B
    assert (R, Y, B, g.stops) == (48828125, 3125, 32, (23, 18))
    # Only bits 0..11 can change. The original Gray bit 11 also
    # depends on bit 12. High fields on adjacent inputs change by
    # one bit precisely at a 4096 boundary. Thus 8192 residues suffice.
    P = 8192
    across = along = joins = 0
    for c, path in enumerate(g.paths):
        D = R-c*Y
        for i in range(P):
            copies = 1+(D-1-i)//P
            # Count and remove non-edges where q = Y-1.
            first = (-1-i)*pow(P, -1, Y) % Y
            omit = 1+(copies-1-first)//Y
            prev = None
            for t in range(32):
                time = min(t, g.stops[c])
                w = path.encode(i, time)
                assert path.decode(w, time) == i
                if prev is not None and prev != w:
                    assert (prev ^ w).bit_count() == 1
                    along += B*copies
                prev = w
                cost = (w ^ path.encode(i+1, time)).bit_count()
                assert cost in (1, 2)
                if cost == 2:
                    across += copies-omit
            assert w == (gray(i) & ~4095) | gray((D-1-i) & 4095)
            if c:
                right = g.paths[0].encode(i+Y, g.stops[0])
                assert (right ^ w).bit_count() == int(i//4096 != (i+Y)//4096)
                if right != w:
                    joins += B*copies
    # Outside the short prefix all words stay in their initial Gray order.
    assert (across, along, joins) == (137439089, 32811587712, 1192000000)
    print('k=5, two-bit edges (x, y inside, y joins):', across, along, joins)
    total = 2*g.width*g.height-g.width-g.height
    print('k=5, one-bit and two-bit edges:', total-across-along-joins, across+along+joins)
    rng = Random(71219)
    for i in [0, 4095, 4096, R-Y-1, R-Y, R-1] + [rng.randrange(R) for _ in range(300)]:
        p, q = divmod(i, Y)
        for u in range(64):
            x, y = 32*q+rng.choice((0, 31)), 64*p+u
            rank = g.encode(x, y)
            assert g.decode(rank) == (x, y)
            for a, b in ((x+1, y), (x, y+1), (x-1, y), (x, y-1)):
                if 0 <= a < g.width and 0 <= b < g.height:
                    assert (g.encode(a, b) ^ rank).bit_count() in (1, 2)
    for r in [0, 1, 10**11-1] + [rng.randrange(10**11) for _ in range(500)]:
        assert g.encode(*g.decode(r)) == r


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    small_stops()
    two()
    five()
    for k in range(1, 101):
        g = decimal_grid(k)
        for r in (0, 1, 10**(2*k+1)-1):
            assert g.encode(*g.decode(r)) == r
    print('Endpoint round trips passed for k = 1..100')
