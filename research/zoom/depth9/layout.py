"""Depth-nine layout. Coordinates and ranks start at zero. No third-party modules."""
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIDE = 10**9
TILES = SIDE//10
lines = (ROOT/'trees.txt').read_text().splitlines()
depth, rx, ry, size = map(int, lines[0].split())
rules = []
for line in lines[1:]:
    it = iter(map(int, line.split()))
    rules.append(tuple(zip(it, it)))
patterns = {}
for line in (ROOT/'patterns.txt').read_text().splitlines():
    z, a, b, *interior = map(int, line.split())
    patterns[z, a, b] = tuple(interior)


@lru_cache(4096)
def axis(root, x):
    if not 0 <= x < SIDE//100:
        raise ValueError('outside grid')
    value = 0
    for digit in f'{x:07d}':
        a, root = rules[root][int(digit)]
        value = 100*value+a
    return value, *divmod(-1-root, 100)


def coarse_cell(r):
    if not 0 <= r < SIDE**2//10000:
        raise ValueError('outside catalogue')
    p, q = rx, ry
    x = y = 0
    for k in range(6, -1, -1):
        slot = r // 100**k % 100
        i, j, p, q = next((i, j, s, t)
                          for i, (a, s) in enumerate(rules[p])
                          for j, (b, t) in enumerate(rules[q]) if a+b == slot)
        x, y = x*10+i, y*10+j
    return x, y


@lru_cache(None)
def board(z, dx, dy):
    """Tile numbers within one 100 by 100 block, in row order."""
    low = z + min(0, dx) + min(0, dy)
    a, b = abs(dx), abs(dy)
    vals = iter(patterns[low, a, b])
    out = [0]*100
    for j in (0, 1):
        for i in (0, 1):
            c = low + i*a + j*b
            for k in range(5):
                out[10*(9-k if j else k) + 9*i] = c+4*k
                out[90*j + (9-k if i else k)] = c-4*k
    for y in range(1, 9):
        for x in range(1, 9):
            out[y*10+x] = next(vals)
    return tuple(out[10*(9-y if dy < 0 else y) + (9-x if dx < 0 else x)]
                 for y in range(10) for x in range(10))


def block(x, y):
    A, left, right = axis(rx, x)
    B, top, bottom = axis(ry, y)
    return A+B, board(16+left+top, right-left, bottom-top)


@lru_cache(8192)
def tile(x, y):
    # Repeat boundary tiles in the single virtual layer outside the grid.
    x, y = max(0, min(TILES-1, x)), max(0, min(TILES-1, y))
    prefix, cells = block(x//10, y//10)
    return 100*prefix + cells[10*(y % 10) + x % 10]


@lru_cache(None)
def options(g):
    """Allowed signed adjustments in units of four, smallest magnitude first."""
    if g == 0:
        return (0,)
    return tuple(a for a in sorted(range(-12, 13), key=abs)
                 if (lambda n: (n ^ (3*n)).bit_count() <= 3)(abs(100*g+4*a)))


def potentials(top, bottom, left, right):
    """Values at NW, NE, SW, SE. Match the sums on the two paths to SE."""
    T, B, L, R = map(options, (top, bottom, left, right))
    if top == bottom and left == right:
        a, b = T[0], L[0]
        return 0, a, b, a+b
    paths = {b+a: b for b in L for a in B}
    for a in T:
        for b in R:
            if a+b in paths:
                return 0, a, paths[a+b], a+b
    raise ValueError('inconsistent corner')


@lru_cache(2048)
def junction(top, bottom, left, right):
    """Four 5 by 5 quadrants. Index from the junction outwards."""
    h = potentials(top, bottom, left, right)
    Q = [{(0, 0): z-min(h)} for z in h]
    links = [(0, 1, top, True), (2, 3, bottom, True),
             (0, 2, left, False), (1, 3, right, False)]
    # Place the endpoint on the tile midline first, for a uniform span bound.
    for k in (4, 1, 2, 3):
        for l, r, g, horizontal in links:
            t = options(g)[0]
            p = (0, k) if horizontal else (k, 0)
            z = next(i for i in range(25) if 0 <= i+t < 25
                     and i not in Q[l].values() and i+t not in Q[r].values())
            Q[l][p], Q[r][p] = z, z+t
    for q in Q:
        free = iter(sorted(set(range(25))-set(q.values())))
        for v in range(1, 5):
            for u in range(1, 5):
                q[u, v] = next(free)
    return Q


def quadrant(x, y, i, j):
    p, q = x+1-i, y+1-j
    color = p % 2 + 2*(q % 2)
    a, b, c, d = (tile(p-1, q-1), tile(p, q-1), tile(p-1, q), tile(p, q))
    return color, junction(b-a, d-c, c-a, d-b)[2*j+i]


def rank(x, y):
    if not (0 <= x < SIDE and 0 <= y < SIDE):
        raise ValueError('outside grid')
    X, u = divmod(x, 10)
    Y, v = divmod(y, 10)
    color, part = quadrant(X, Y, int(u < 5), int(v < 5))
    return 100*tile(X, Y) + 4*part[min(u, 9-u), min(v, 9-v)] + color


def cell(r):
    prefix, low = divmod(r, 100)
    X, Y = coarse_cell(prefix//100)
    v, u = divmod(block(X, Y)[1].index(prefix % 100), 10)
    X, Y = 10*X+u, 10*Y+v
    z, color = divmod(low, 4)
    i = 1 - ((X ^ color) & 1)
    j = 1 - ((Y ^ (color >> 1)) & 1)
    _, part = quadrant(X, Y, i, j)
    u, v = next(p for p in part if part[p] == z)
    return 10*X + (u if i else 9-u), 10*Y + (v if j else 9-v)


def encode(x, y, offset=0):
    if offset < 0:
        raise ValueError('negative offset')
    s = rank(x, y) + offset
    return s ^ (s >> 1)


def decode(word, offset=0):
    if word < 0 or offset < 0:
        raise ValueError('negative argument')
    step = 1
    while word >> step:
        word ^= word >> step
        step *= 2
    return cell(word-offset)
