"""Proof checks for the two free levels. No external dependencies."""
from collections import Counter
from functools import lru_cache
from itertools import product
import layout as L

if not __debug__:
    raise RuntimeError('enable assertions')


@lru_cache(None)
def weight(n):
    """Signed expansion by repeated halving, independent of the reader shortcut."""
    n = abs(n)
    w = 0
    while n:
        if n & 1:
            w += 1
            n -= 2 - n % 4
        n //= 2
    return w


def cost(g):
    return 2*weight(g) - g % 2


@lru_cache(None)
def adjustments(g):
    if not g:
        return (0,)
    good = tuple(t for t in sorted(range(-12, 13), key=abs)
                 if weight(100*g+4*t) <= 3)
    assert good and good == L.options(g)
    return good


def axes():
    assert L.depth == 7 and L.size == len(L.rules) == len(L.lines)-1
    info = {}
    for i, row in enumerate(L.rules):
        assert len(L.lines[i+1].split()) == 20 and len(row) == 10
        digits = tuple(sorted(p for p, _ in row))
        assert len(set(digits)) == 10 and digits[0] == 0 and digits[-1] < 100
        tags, joins = Counter(), Counter()
        for j, (p, child) in enumerate(row):
            assert child < i
            if child < 0:
                pair = divmod(-1-child, 100)
                seq, a, b = (), (0, pair[0]), (0, pair[1])
                tags[pair] += 1
            else:
                seq, a, b, labels, edges = info[child]
                tags.update(labels)
                joins.update(edges)
            h = 100**len(seq)
            if j == 0:
                below = seq
                first = (a[0]+p*h, a[1])
            else:
                assert below == seq
                g = a[0]+p*h-last[0]
                assert g
                joins[100*g+a[1]-last[1]] += 1
            last = (b[0]+p*h, b[1])
        assert sum(tags.values()) == 10**(len(below)+1) == sum(joins.values())+1
        info[i] = below+(digits,), first, last, tags, joins
    X, Y = (info[k] for k in (L.rx, L.ry))
    assert len(X[0]) == len(Y[0]) == 7
    for A, B in zip(X[0], Y[0]):
        assert sorted(a+b for a in A for b in B) == list(range(100))
    for (seq, _, _, tags, edges), span, steps in (
            (X, 34, (2, 18)), (Y, 31, (1, 5, 9, 23))):
        assert all(0 <= a <= span and 0 <= b <= span and abs(a-b) in steps
                   for a, b in tags)
        assert all(abs(g) >= 66 and adjustments(g) for g in edges)
        print('Axis tags', len(tags), 'distinct seam steps', len(edges),
              'lines', sum(edges.values()))
    return X, Y


def corner(steps):
    T, B, Lf, R = map(adjustments, steps)
    # Independently check intersection of both paths through the square.
    assert {a+b for a in T for b in R} & {b+a for b in Lf for a in B}
    z, u, v, w = L.potentials(*steps)
    assert u-z in T and w-v in B and v-z in Lf and w-u in R
    assert max(z,u,v,w)-min(z,u,v,w) <= 24
    for g, t in zip(steps, (u-z,w-v,v-z,w-u)):
        # At maximum arm shift the corner uses that same shift.
        a = adjustments(g)[0]
        assert abs(a) < 12 or a == t


def interiors(X, Y):
    cases = set()
    for (a,b), (c,d) in product(X[3], Y[3]):
        cases.add((16+a+c, b-a, d-c))
    used, configs = set(), set()
    for z, dx, dy in cases:
        key = z+min(dx,0)+min(dy,0), abs(dx), abs(dy)
        used.add(key)
        assert len(L.patterns[key]) == 64
        grid = L.board(z, dx, dy)
        assert sorted(grid) == list(range(100))
        for i, j, k in product(range(2), range(2), range(5)):
            h = z+i*dx+j*dy
            assert grid[(9-k if j else k)*10+9*i] == h+4*k
            assert grid[90*j+(9-k if i else k)] == h-4*k
        for p in range(90):
            if p % 10 == 9:
                continue
            a, b, c, d = (grid[p+s] for s in (0,1,10,11))
            steps = b-a, d-c, c-a, d-b
            configs.add(steps)
    assert used == set(L.patterns)
    for steps in configs:
        corner(steps)
        assert all(abs(adjustments(g)[0]) <= 11 for g in steps)
    print('Oriented boards', len(cases), 'stored patterns', len(used))
    print('Internal junctions', 81*len(cases), 'distinct step tuples', len(configs))
    return configs


def seams(X, Y, configs):
    # On a block boundary, steps along the perimeter are ±4 or the
    # perpendicular endpoint difference. Virtual copies outside have gap 0.
    H = set(X[4]) | {0}
    V = set(Y[4]) | {0}
    cross = set(product(H,V))
    cross.update(product(H, (4,-4,1,-1,5,-5,9,-9,23,-23)))
    cross.update(product((4,-4,2,-2,18,-18), V))
    for a,b in cross:
        s = a,a,b,b
        corner(s)
        configs.add(s)
    print('Separable seam cases including virtual neighbours', len(cross))
    return configs


def check_quadrants(configs):
    spans = {}
    for steps in configs:
        parts = L.junction(*steps)
        for i, q in enumerate(parts):
            assert sorted(q.values()) == list(range(25))
            for u,v in q:
                if u == 4 or v == 4:
                    key = (u,v)
                    if u == 0:
                        key += (steps[i//2], i%2)
                    if v == 0:
                        key += (steps[2+i%2], i//2)
                    spans.setdefault(key, set()).add(q[u,v])
        for k in range(5):
            for i in (0,1):
                assert parts[2*i+1][0,k]-parts[2*i][0,k] in adjustments(steps[i])
                assert parts[i+2][k,0]-parts[i][k,0] in adjustments(steps[2+i])
    width = max(max(s)-min(s) for s in spans.values())
    assert width <= 9
    assert max(cost(4*k) for k in range(1,25)) <= 6
    assert max(cost(k) for k in range(1,40)) <= 6
    print('Checked step tuples', len(configs), 'largest midline span', width)
    print('Grid edges', 2*L.SIDE*(L.SIDE-1))


if __name__ == '__main__':
    X, Y = axes()
    check_quadrants(seams(X, Y, interiors(X, Y)))
