"""Depth eight. Coordinates run from zero to 99,999,999 on both axes."""
from functools import lru_cache
from pathlib import Path

N = 10**7
lines = Path(__file__).with_name("coarse.txt").read_text().splitlines()
height, rx, ry, count = map(int, lines[0].split())
rules = []
for line in lines[1:]:
    it = iter(map(int, line.split()))
    rules.append(tuple(zip(it, it)))


def axis(root, x):
    if not 0 <= x < N:
        raise ValueError("coordinate outside grid")
    value = 0
    for digit in f"{x:07d}":
        a, root = rules[root][int(digit)]
        value = 100*value + a
    return value


def coarse_cell(r):
    if not 0 <= r < N*N:
        raise ValueError("rank outside catalogue")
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
def correction(g):
    """A signed correction in units of four. Prefer smallest magnitude."""
    for a in sorted(range(-10, 11), key=abs):
        x = abs(100*g + 4*a)
        if ((3*x) ^ x).bit_count() <= 3:
            return a
    raise ValueError(f"uncovered step {g}")


def shift(root, line):
    if line in (0, N):
        return 0
    return correction(axis(root, line) - axis(root, line-1))


@lru_cache(None)
def junction(a, b):
    """Return four 5 by 5 arrays, indexed by side i,j and distance u,v."""
    blocks = {}
    for i in (0, 1):
        for j in (0, 1):
            blocks[i, j] = {(0, 0): max(-a, 0) + max(-b, 0) + i*a + j*b}

    def connect(left, right, delta, direction):
        free = [z for z in range(25) if 0 <= z+delta < 25
                and z not in left.values() and z+delta not in right.values()]
        if len(free) < 4:
            raise ValueError("no seam")
        for k, z in enumerate(free[:4], 1):
            pos = (0, k) if direction == 'x' else (k, 0)
            left[pos], right[pos] = z, z+delta

    for j in (0, 1):
        connect(blocks[0, j], blocks[1, j], a, 'x')
    for i in (0, 1):
        connect(blocks[i, 0], blocks[i, 1], b, 'y')
    for block in blocks.values():
        unused = iter(sorted(set(range(25)) - set(block.values())))
        for v in range(1, 5):
            for u in range(1, 5):
                block[u, v] = next(unused)
    return blocks


def quadrant(x, y, i, j):
    # i=1 for a tile to the right of the junction. j=1 for a tile below it.
    p, q = x+1-i, y+1-j
    color = p % 2 + 2*(q % 2)
    block = junction(shift(rx, p), shift(ry, q))[i, j]
    return color, block


def rank(x, y):
    X, u = divmod(x, 10)
    Y, v = divmod(y, 10)
    base = axis(rx, X) + axis(ry, Y)
    color, block = quadrant(X, Y, int(u < 5), int(v < 5))
    return 100*base + 4*block[min(u, 9-u), min(v, 9-v)] + color


def cell(r):
    base, low = divmod(r, 100)
    X, Y = coarse_cell(base)
    z, color = divmod(low, 4)
    i = 1 - ((X ^ color) & 1)
    j = 1 - ((Y ^ (color >> 1)) & 1)
    _, block = quadrant(X, Y, i, j)
    u, v = next(p for p in block if block[p] == z)
    return 10*X + (u if i else 9-u), 10*Y + (v if j else 9-v)


def encode(x, y, offset=0):
    if offset < 0:
        raise ValueError("negative offset")
    s = rank(x, y) + offset
    return s ^ (s >> 1)


def decode(word, offset=0):
    if word < 0 or offset < 0:
        raise ValueError("negative argument")
    step = 1
    while word >> step:
        word ^= word >> step
        step *= 2
    return cell(word-offset)
