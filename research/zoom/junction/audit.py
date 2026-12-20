"""Expand both coarse axes and weight complete tile types by multiplicity."""
from collections import Counter
from functools import lru_cache
import layout as L
from verify import cost

if not __debug__:
    raise RuntimeError('enable assertions')


def values(node, h, base=0):
    if not h:
        assert node == -1
        yield base
    else:
        for digit, child in L.rules[node]:
            yield from values(child, h-1, 100*base+digit)


@lru_cache(None)
def step(g):
    delta = min((a for a in range(-10, 11) if cost(100*g+4*a) <= 6), key=abs)
    assert L.correction(g) == delta
    return delta, cost(100*g+4*delta)


def contexts(root, hist):
    path = values(root, 7)
    last = next(path)
    left = 0
    out = Counter()
    for x, r in enumerate(path):
        right, weight = step(r-last)
        hist[weight] += 10*L.N
        out[x % 2, left, right] += 1
        left, last = right, r
    out[(L.N-1) % 2, left, 0] += 1
    assert sum(out.values()) == L.N
    return out


def tile(p, a, b, q, c, d):
    board = [[None]*10 for _ in range(10)]
    for i, sx in enumerate((b, a)):
        for j, sy in enumerate((d, c)):
            col = (p ^ (1-i)) + 2*(q ^ (1-j))
            for (u, v), z in L.junction(sx, sy)[i, j].items():
                board[v if j else 9-v][u if i else 9-u] = col+4*z
    assert sorted(sum(board, [])) == list(range(100))
    return board


def audit():
    hist = Counter()
    X, Y = contexts(L.rx, hist), contexts(L.ry, hist)
    lookup = [0]+[cost(k) for k in range(1, 100)]
    for x, nx in X.items():
        for y, ny in Y.items():
            board = tile(*x, *y)
            m = nx*ny
            for i, row in enumerate(board):
                for j, v in enumerate(row):
                    if i:
                        hist[lookup[abs(v-board[i-1][j])]] += m
                    if j:
                        hist[lookup[abs(v-row[j-1])]] += m
    assert min(hist) >= 1 and max(hist) == 6
    assert sum(hist.values()) == 2*(10*L.N)*(10*L.N-1)
    print('Tile contexts', len(X), len(Y), len(X)*len(Y))
    for k, v in sorted(hist.items()):
        print(k, v)
    print('Sum of edgewise maxima', sum(k*v for k, v in hist.items()))
    print('Grid edges', sum(hist.values()))


if __name__ == '__main__':
    audit()
