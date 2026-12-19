"""Note 05. Exact-prefix grid queries for a family of rectangles.

Requires direct_grid.py from the same directory. All coordinates start at zero.
"""
import argparse
from math import gcd

from direct_grid import BlockOrder, Grid, gray, ungray


def intervals(points):
    p = sorted(set(points))
    return [(x, y) for x, y in zip(p, p[1:]) if x < y]


# A piece (x,y,n) translates [x,x+n) onto [y,y+n).
def apply(pieces, u):
    for x, y, length in pieces:
        if x <= u < x+length:
            return y+(u-x)
    raise ValueError('outside permutation')


def inverse(pieces):
    return [(y, x, length) for x, y, length in pieces]


def compose(first, second):
    result = []
    for x, y, n in first:
        for u, v, m in second:
            s, e = max(y, u), min(y+n, u+m)
            if s < e:
                result.append((x+s-y, v+s-u, e-s))
    return result


def plan(parts):
    """Return prefix lengths sending each input position to its destination."""
    stack = [(y, n, 1) for x, y, n in sorted(parts)]
    flips = []

    def turn(end):
        length = sum(n for _, n, _ in stack[:end])
        stack[:end] = [(y, n, -sign) for y, n, sign in reversed(stack[:end])]
        if length > 1:
            if flips and flips[-1] == length:
                flips.pop()
            else:
                flips.append(length)

    while stack:
        j = max(range(len(stack)), key=lambda i: stack[i][0])
        if j != len(stack)-1 or stack[j][2] == -1:
            if j:
                turn(j+1)
            if stack[0][2] == 1:
                turn(1)
            turn(len(stack))
        stack.pop()
    return tuple(flips)


class RotationOrder(BlockOrder):
    """No assumptions on the direction or period of the modular rotation."""
    def __init__(self, a, B, t, K):
        q = 1 << a
        g = gcd(t, q)
        if not (a >= 1 and 0 <= t < q and 0 <= K < q and K % g == 0
                and B >= 16 and B & (B-1) == 0):
            raise ValueError('invalid rotation parameters')
        self.a, self.B, self.t, self.K, self.Q = a, B, t, K, q
        self.period = q//g
        self.g = g
        self.inv = pow(t//g, -1, self.period) if self.period > 1 else 0
        J = q//2
        self.b = b = min(K, q-K, t, q-t)
        self.lo = lo = max(0, K-J)
        # Target channels, indexed by the colours of the outgoing transition.
        targets = {(0, 1): [(lo, lo+b)], (1, 0): [(lo+J, lo+J+b)],
                   (0, 0): [(0, lo), (lo+b, K)], (1, 1): [(K, lo+J), (lo+J+b, q)]}
        self.assign = []
        paired = []
        for x, end in intervals([0, K, (-t) % q, (K-t) % q, q]):
            colors = (int(x >= K), int((x+t) % q >= K))
            queue = targets[colors]
            while x < end:
                y, stop = queue[0]
                if y == stop:
                    queue.pop(0)
                    continue
                length = min(end-x, stop-y)
                self.assign.append((x, y, length))
                paired.append((x, self.mate(y), length))
                queue[0] = y+length, stop
                x += length
        self.reverse_assign = inverse(self.assign)
        # Decrement the copy number on the first address of each period.
        dec = [(x, K+(x-K-1) % g if K <= x < K+g else x, y-x)
               for x, y in intervals([0, K, K+1, K+g, q])]
        pred = compose(dec, [(x, (x-t) % q, y-x) for x, y in intervals([0, t, q])])
        self.parts = compose(compose(self.reverse_assign, pred), paired)
        red = [(x, y, n) for x, y, n in self.parts if x < K]
        blue = [(q-x-n, q-y-n, n) for x, y, n in self.parts if x >= K]
        assert len(self.assign) <= 5 and len(self.parts) <= 13
        assert all(x+n <= K and y+n <= K for x, y, n in red)
        assert all(x+n <= q-K and y+n <= q-K for x, y, n in blue)
        self.programs = plan(red), plan(blue)
        self.rounds = a*max(map(len, self.programs))
        if self.rounds > B//4-2:
            raise ValueError('not enough layers for this schedule')

    def mate(self, u):
        J = self.Q//2
        return u ^ J if self.lo <= u % J < self.lo+self.b else u

    def outgoing(self, p):
        r = (p*self.t+self.K) % self.Q + p//self.period
        return apply(self.assign, r)

    def block(self, u):
        r = apply(self.reverse_assign, u)
        z, copy = divmod(r, self.g)
        return copy*self.period + (z-self.K//self.g)*self.inv % self.period


class FamilyGrid(Grid):
    """Use the maximal dyadic W <= m, with one block of B chains per address."""
    def __init__(self, m, n, B):
        if m < 2 or n < 2 or B < 16 or B & (B-1) or n % B:
            raise ValueError('require m,n >= 2 and a power B >= 16 dividing n')
        W = 1 << (m.bit_length()-1)
        if W <= B:
            raise ValueError('need W > B')
        Q = W//B
        d, t = divmod(m-W, Q)
        if 3*(d+bool(t)) > B:
            raise ValueError('spikes are too close')
        self.C, R = divmod(m*n, W)
        self.order = RotationOrder(Q.bit_length()-1, B, t, R//B)
        self.m, self.n, self.W, self.d = m, n, W, d
        self.width, self.height = m, n
        self.ax = self.ay = 0

    def H(self, z):
        p, s = divmod(z, self.order.B)
        return p*self.d + min(s//3, self.d) + p*self.order.t//self.order.Q


class UnitGrid:
    """Product labelling when at least one side is a power of two."""
    def __init__(self, m, n):
        self.width, self.height = m, n
        self.swap = bool(m & (m-1))
        self.base, other = (n, m) if self.swap else (m, n)
        if m <= 0 or n <= 0 or self.base & (self.base-1):
            raise ValueError('one side must be a power of two')
        self.mask = other >> 1

    def encode(self, x, y):
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError('outside the grid')
        i, j = (y, x) if self.swap else (x, y)
        return self.base*(gray(j) ^ self.mask)+gray(i)

    def decode(self, r):
        if not 0 <= r < self.width*self.height:
            raise ValueError('outside the prefix')
        j, i = divmod(r, self.base)
        x, y = ungray(i), ungray(j ^ self.mask)
        return (y, x) if self.swap else (x, y)


def layout(m, n):
    if m <= 0 or n <= 0:
        raise ValueError('positive dimensions required')
    if not m & (m-1) or not n & (n-1):
        return UnitGrid(m, n)
    # Prefer large blocks. Also accept smaller ones if their actual program fits.
    B = min(n & -n, 1 << (m.bit_length()-2))
    while B >= 16:
        try:
            return FamilyGrid(m, n, B)
        except ValueError:
            B //= 2
    raise ValueError('no schedule found in this orientation, try transposing the grid')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('width', type=int)
    ap.add_argument('height', type=int)
    query = ap.add_subparsers(dest='cmd', required=True)
    enc = query.add_parser('encode')
    enc.add_argument('x', type=int)
    enc.add_argument('y', type=int)
    query.add_parser('decode').add_argument('rank', type=int)
    query.add_parser('info')
    args = ap.parse_args()
    grid = layout(args.width, args.height)
    if args.cmd == 'encode':
        print(grid.encode(args.x, args.y))
    elif args.cmd == 'decode':
        print(*grid.decode(args.rank))
    elif isinstance(grid, UnitGrid):
        print('Optimal maximum:', int(grid.width*grid.height > 1))
    else:
        o = grid.order
        print('Optimal maximum: 2. W, B, Q, t, K, gcd, rounds:',
              grid.W, o.B, o.Q, o.t, o.K, o.g, o.rounds)
