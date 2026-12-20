"""Exact edge histogram from axis contexts and four-quadrant signatures."""
from collections import Counter
from functools import lru_cache
from itertools import product
import layout as L
from verify import cost

if not __debug__:
    raise RuntimeError("enable assertions")


def axis(root):
    # Expand every axis entry. Neighbouring block boundaries have constant
    # signed tile gaps, even where they meet another block boundary.
    def walk(node, val):
        if node < 0:
            yield val, divmod(-1-node, 100)
        else:
            for digit, child in L.rules[node]:
                yield from walk(child, 100*val+digit)

    items = walk(root, 0)
    prev, tag = next(items)
    left = 0
    counts = Counter()
    for v, pair in items:
        right = (v-prev)*100+pair[0]-tag[1]
        counts[tag, left, right] += 1
        left, prev, tag = right, v, pair
    counts[tag, left, 0] += 1
    assert sum(counts.values()) == 10**7
    return counts



def contexts(counts):
    # At each local coordinate, only a boundary tile needs an external gap.
    out = {}
    for (tag, before, after), n in counts.items():
        A = out.setdefault(tag, [Counter() for _ in range(10)])
        for i in range(10):
            A[i][before if i==0 else after if i==9 else None] += n
    return out


@lru_cache(None)
def parts(top, bottom, left, right):
    return L.junction(top, bottom, left, right)


@lru_cache(None)
def score(g, h):
    return cost(100*g+4*h)


def audit(X, Y, side):
    local, outside = Counter(), Counter()
    # Each tile contributes its 180 interior edges. Count only outgoing
    # (right and lower) seams, so every real crossing appears exactly once.
    for (l,r), xset in X.items():
        for (t,b), yset in Y.items():
            board = L.board(16+l+t, r-l, b-t)
            for y, ys in enumerate(yset):
                for x, xs in enumerate(xset):
                    # At an external seam the two incident parallel steps
                    # coincide. Clamp indices for the perpendicular steps.
                    def corner(i,j):
                        a = min(9, max(0, x+i))
                        c = min(9, max(0, y+j))
                        return board[10*c+a]
                    Q = [corner(i,j) for j in (-1,0,1) for i in (-1,0,1)]
                    H = [(Q[k+1]-Q[k] if x else None,
                          Q[k+2]-Q[k+1] if x<9 else None) for k in (0,3,6)]
                    V = [(Q[k+3]-Q[k] if y else None,
                          Q[k+6]-Q[k+3] if y<9 else None) for k in (0,1,2)]
                    for (ex,nx),(ey,ny) in product(xs.items(),ys.items()):
                        h0,h1,h2,h3,h4,h5 = (ex if g is None else g for row in H for g in row)
                        v0,v1,v2,v3,v4,v5 = (ey if g is None else g for row in V for g in row)
                        config = ((h0,h2,v0,v2),(h1,h3,v2,v4),
                                  (h2,h4,v1,v3),(h3,h5,v3,v5))
                        m = nx*ny
                        # All four corners are at tile lines with parities
                        # determined by the local tile coordinates alone.
                        local[x%2,y%2,config] += m
                        if h3:
                            outside[config[1], 'upper'] += m
                            outside[config[3], 'lower'] += m
                        if v3:
                            outside[config[2], 'left'] += m
                            outside[config[3], 'right'] += m
    print('Tile signatures',len(local),'seam signatures',len(outside),flush=True)
    assert sum(local.values()) == (side//10)**2
    assert sum(outside.values()) == 4*(side//10)*(side//10-1)
    hist = Counter()
    for (steps, face), n in outside.items():
        P = parts(*steps)
        for k in range(5):
            if face in ('upper','lower'):
                j = int(face=='upper')
                g = steps[j]
                h = P[2*j+1][0,k]-P[2*j][0,k]
            else:
                i = int(face=='left')
                g = steps[2+i]
                h = P[i+2][k,0]-P[i][k,0]
            hist[score(g,h)] += n
    print('Across tiles',sorted(hist.items()),flush=True)
    table = [0]+[cost(i) for i in range(1,100)]
    @lru_cache(None)
    def piece(s,k):
        Q = parts(*s)[3-k]
        counts = [0]*7
        for (u,v),z in Q.items():
            if u:
                counts[table[4*abs(z-Q[u-1,v])]] += 1
            if v:
                counts[table[4*abs(z-Q[u,v-1])]] += 1
        return counts, tuple(4*Q[4,j] for j in range(5)), tuple(4*Q[i,4] for i in range(5))

    for (x,y,config), n in local.items():
        P = [piece(s,k) for k,s in enumerate(config)]
        for counts, _, _ in P:
            for w in (2,4,6):
                hist[w] += counts[w]*n
        for k in (0,1):
            for a,b in zip(P[2*k][1], P[2*k+1][1]):
                hist[table[abs(a-b+2*x-1)]] += n
            for a,b in zip(P[k][2], P[k+2][2]):
                hist[table[abs(a-b+4*y-2)]] += n
    assert min(hist) >= 1 and max(hist) == 6
    assert sum(hist.values()) == 2*side*(side-1)
    print('All edges', sorted(hist.items()))
    print('Total',sum(hist.values()))
    print('Sum of worst costs',sum(k*v for k,v in hist.items()))
    return hist


if __name__ == '__main__':
    audit(contexts(axis(L.rx)), contexts(axis(L.ry)), L.SIDE)
