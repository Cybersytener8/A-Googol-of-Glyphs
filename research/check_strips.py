"""Reproduce Note 06 with Python 3.10+. Assertions must be enabled."""
from random import Random
from strip_grid import Reversal, StripGrid, decimal_grid, gray


def trace(D, i):
    """Apply the individual updates, independent of the closed form."""
    word = gray(i)
    yield word
    if i >= D or D < 2:
        return
    j = D-1-i
    v = 0
    while not (D >> v) & 1:
        v += 1
    if v:
        word ^= 1 << (v-1)
        yield word
    for r in range(v, (D-1).bit_length()):
        word ^= (word ^ j ^ (D >> 1)) & (1 << r)
        yield word
        if r > v:
            word ^= (word ^ gray(j)) & (1 << (r-1))
            yield word
    assert word == gray(j)


def paths():
    states = 0
    for D in range(257):
        p = Reversal(D)
        rows = [list(trace(D, i)) for i in range(D+3)]
        assert max(map(len, rows)) == p.rounds+1
        allowed = {gray(i) for i in range(D)}
        for t in range(p.rounds+2):
            words = [p.encode(i, t) for i in range(D+3)]
            assert set(words[:D]) == allowed
            for i, w in enumerate(words):
                states += 1
                assert p.decode(w, t) == i and w == rows[i][min(t, len(rows[i])-1)]
                assert (w ^ p.encode(i, t+1)).bit_count() <= 1
                if i and i != D:
                    assert (w ^ words[i-1]).bit_count() in (1, 2)
    print('D = 0..256, word checks including idle and tail:', states)


def exhaustive(g):
    used = bytearray(g.width*g.height)
    prev = None
    edges = 0
    for y in range(g.height):
        row = [g.encode(x, y) for x in range(g.width)]
        for x, w in enumerate(row):
            assert not used[w] and g.decode(w) == (x, y)
            used[w] = 1
            if x:
                assert (w ^ row[x-1]).bit_count() in (1, 2)
                edges += 1
            if y:
                assert (w ^ prev[x]).bit_count() in (1, 2)
                edges += 1
        prev = row
    assert all(used) and edges == 2*len(used)-g.width-g.height
    return edges


def probe(g, rng):
    def check(x, y):
        w = g.encode(x, y)
        assert g.decode(w) == (x, y)
        for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            u, v = x+dx, y+dy
            if 0 <= u < g.width and 0 <= v < g.height:
                assert (w ^ g.encode(u, v)).bit_count() in (1, 2)

    N = g.width*g.height
    for w in [0, 1, N//2, N-1] + [rng.randrange(N) for _ in range(250)]:
        x, y = g.decode(w)
        assert g.encode(x, y) == w
        check(x, y)
    if isinstance(g, StripGrid):
        for c in (0, 1):
            for t in [*range(g.rounds+1), g.A-1]:
                for p in (0, g.X-2, g.X-1, rng.randrange(g.X)):
                    q = rng.choice((0, 1, g.Y-2, g.Y-1, rng.randrange(g.Y)))
                    check(q*g.B+rng.choice((0, g.B-1)), (2*p+c)*g.A+(t if c else g.A-1-t))


def certificates():
    for k in (1, 3, 4):
        g = decimal_grid(k)
        W, R = g.W, g.m*g.n % g.W
        assert g.H(W) == g.m-W
        for i in range(W):
            assert sum(g.spike(i+h) for h in range(4)) <= 1
            name = g.order.name(i)
            assert g.order.index(name) == i
            assert (name ^ g.order.name((i+1) % W)).bit_count() == 1
            assert g.n+g.H(i+g.n)-g.H(i) == g.C+int(name < R)
        # Check the complete local step rule over a period of row types.
        prev = []
        for j in range(W+1):
            row = []
            for i in range(W):
                E = j+g.H(i+j)-g.H(i)
                part = [(i, E)]
                if g.spike(i+j):
                    part.append((i, E+1))
                    if not g.forward(i, j):
                        part.reverse()
                row.extend(part)
            assert len(row) == g.m
            for pairs in (zip(row, row[1:]), zip(prev, row)):
                for (i, a), (l, b) in pairs:
                    assert abs(i-l) <= 1 and 1 <= abs(i-l)+abs(a-b) <= 2
            prev = row
        print('k =', k, 'chain names and row types checked:', W)


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    paths()
    certificates()
    num = edges = 0
    for X in range(1, 10):
        for Y in range(1, 10):
            T = max(Reversal(D).rounds for D in (X*Y, (X-1)*Y))
            for B in (1, 2, 4):
                edges += exhaustive(StripGrid(X, Y, 1 << T.bit_length(), B, B == 2))
                num += 1
    print(num, 'complete strip grids, edges:', edges)
    print('10 x 100, edges:', exhaustive(decimal_grid(1)))
    rng = Random(20261219)
    for k in (1, 3, 4, 6, 7, 14, 50, 100, 250):
        g = decimal_grid(k)
        assert (g.width, g.height) == (10**k, 10**(k+1))
        probe(g, rng)
        print('k =', k, 'round trips and neighbour probes passed')
    g = decimal_grid(14)
    assert g.encode(0, 16382) ^ g.encode(0, 16381) == (1 << 15) + (1 << 30)
    g = decimal_grid(50)
    N = g.width*g.height
    assert g.rounds == 469 and (N-1).bit_length() == 336
    assert (N*g.rounds//g.A+g.height*(g.Y-1))*10**15 < 209*(2*N-g.width-g.height)


if __name__ == '__main__':
    main()
