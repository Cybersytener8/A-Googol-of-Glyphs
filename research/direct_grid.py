"""Random access to the exact two-change layout. No external dependencies.

python3 research/direct_grid.py encode 5 1
python3 research/direct_grid.py decode 0
python3 research/direct_grid.py step 0 0
"""
import argparse


def gray(value):
    return value ^ (value >> 1)


def ungray(value):
    shift = 1
    while shift < value.bit_length():
        value ^= value >> shift
        shift <<= 1
    return value


def flip_prefix(x, size, digits, done, undo=False):
    """Apply (or undo) the first 'done' stages of a padded prefix reversal."""
    if x >= size:
        return x
    if done >= digits:
        return size - 1 - x
    stages = reversed(range(done)) if undo else range(done)
    for k in stages:
        bit = 1 << k
        lower = x & (bit-1)
        x ^= (size-1-lower) & bit
    return x


# From the external join toward layer 2. Bits are (layer, lane, port).
# Entries are indexed by (odd Hamming weight, matched, arm).
CAPS = {}
for odd in (0, 1):
    for paired in (0, 1):
        for lane in (0, 1):
            if odd and paired:
                path = ((2, 6, 4, 5), (0, 1, 3, 7))[lane]
            else:
                p = 2*lane + odd
                path = (p, p ^ 1, p ^ 5, p ^ 4)
            CAPS[odd, paired, lane] = path


class BlockOrder:
    def __init__(self, a, B, t, K):
        self.a, self.B, self.t, self.K = a, B, t, K
        self.Q = Q = 1 << a
        if not (0 < t <= K < Q//2 and t % 2 == 1 and B & (B-1) == 0 and B//4-2 >= 9*a):
            raise ValueError('unsupported block parameters')
        self.inv = pow(t, -1, Q)
        self.L = L = Q//2-K+t
        S = Q-K
        # Red rotates left. Complemented blue rotates right, right, left.
        self.programs = ((t, K, K-t), (L-t, L, t, S-t, S, t, t, L, L-t))

    def A(self, x, undo=False):
        first = self.Q-self.L
        if x < first:
            return x
        return first+(x-first+(-self.t if undo else self.t)) % self.L

    def mate(self, u):
        half = self.Q//2
        return u ^ half if self.K-self.t <= u % half < self.K else u

    def route(self, u, rounds, undo=False):
        blue = u >= self.K
        mask = self.Q-1 if blue else 0
        x = u ^ mask
        program = self.programs[blue]
        for j in (reversed(range(len(program))) if undo else range(len(program))):
            count = rounds-self.a*j
            if count > 0:
                x = flip_prefix(x, program[j], self.a, count, undo)
        return x ^ mask

    def outgoing(self, p):
        return self.A((p*self.t+self.K) % self.Q)

    def block(self, u):
        return (self.A(u, True)-self.K)*self.inv % self.Q

    def name(self, i):
        p, h = divmod(i, self.B)
        lane = int(h >= self.B//2)
        if lane:
            h = self.B-1-h
            u = self.outgoing(p)
        else:
            u = self.mate(self.outgoing((p-1) % self.Q))
        if h < 4:
            low = CAPS[u.bit_count() % 2, self.mate(u) != u, lane][h]
        else:
            layer, out = divmod(h, 2)
            if lane:
                u = self.route(u, layer-2+out)
            port = (u.bit_count()+layer+out) % 2
            low = 4*gray(layer)+2*lane+port
        return u*self.B+low

    def index(self, word):
        u, low = divmod(word, self.B)
        if low < 8:
            flags = u.bit_count() % 2, self.mate(u) != u
            lane = int(low not in CAPS[flags+(0,)])
            h = CAPS[flags+(lane,)].index(low)
        else:
            layer = ungray(low >> 2)
            lane = (low >> 1) & 1
            out = (low+u.bit_count()+layer) % 2
            h = 2*layer+out
            if lane:
                u = self.route(u, layer-2+out, True)
        if lane:
            h = self.B-1-h
            p = self.block(u)
        else:
            p = (self.block(self.mate(u))+1) % self.Q
        return p*self.B+h


class Grid:
    def __init__(self, m=5**50, n=5**51 << 12, a=104, B=4096, ax=50, ay=39):
        Q = 1 << a
        W = Q*B
        d, t = divmod(m-W, Q)
        if not (n > 0 and n % B == 0 and d >= 0 and 4*(d+1) <= B):
            raise ValueError('unsupported chain parameters')
        C, R = divmod(m*n, W)
        self.order = BlockOrder(a, B, t, R//B)
        self.m, self.n, self.W, self.C, self.d = m, n, W, C, d
        self.ax, self.ay = ax, ay
        self.width, self.height = m << ax, n << ay

    def H(self, z):
        p, s = divmod(z, self.order.B)
        return p*self.d + min(s//4, self.d) + p*self.order.t//self.order.Q

    def spike(self, z):
        return self.H(z+1) != self.H(z)

    def forward(self, i, j):
        return any(self.spike(j-h) and not self.spike(i-h) for h in (0, 1))

    def coarse(self, x, j):
        # b_i(j) <= x iff i + H(i+j) <= x + H(j).
        start = self.H(j)
        lo, hi = 0, self.W
        while hi-lo > 1:
            i = (lo+hi)//2
            if i+self.H(i+j) <= x+start:
                lo = i
            else:
                hi = i
        i = lo
        off = x-i-self.H(i+j)+start
        if self.spike(i+j) and not self.forward(i, j):
            off = 1-off
        k = j+self.H(i+j)-self.H(i)+off
        return self.W*(gray(k) ^ (self.C//2))+self.order.name(i)

    def uncoarse(self, word):
        high, low = divmod(word, self.W)
        i = self.order.index(low)
        k = ungray(high ^ (self.C//2))
        start = self.H(i)
        lo, hi = 0, self.n
        while hi-lo > 1:
            j = (lo+hi)//2
            if j+self.H(i+j) <= k+start:
                lo = j
            else:
                hi = j
        j = lo
        off = k-j-self.H(i+j)+start
        if self.spike(i+j) and not self.forward(i, j):
            off = 1-off
        return i+self.H(i+j)-self.H(j)+off, j

    def encode(self, x, y):
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError('outside the rectangle')
        i, j = x >> self.ax, y >> self.ay
        # Masking the Gray word to its bottom bits gives the reflected tile.
        u = gray(x) % (1 << self.ax)
        v = gray(y) % (1 << self.ay)
        return ((self.coarse(i, j) << self.ay | v) << self.ax) | u

    def decode(self, rank):
        if not 0 <= rank < self.width*self.height:
            raise ValueError('outside the prefix')
        rest, u = divmod(rank, 1 << self.ax)
        word, v = divmod(rest, 1 << self.ay)
        i, j = self.uncoarse(word)
        x = ungray((gray(i) << self.ax) | u)
        y = ungray((gray(j) << self.ay) | v)
        return x, y


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='cmd', required=True)
    for command in ('encode', 'step'):
        sub = commands.add_parser(command)
        sub.add_argument('x', type=int)
        sub.add_argument('y', type=int)
    commands.add_parser('decode').add_argument('rank', type=int)
    args = parser.parse_args()
    grid = Grid()
    if args.cmd == 'decode':
        print(*grid.decode(args.rank))
    elif args.cmd == 'encode':
        print(grid.encode(args.x, args.y))
    else:
        r = grid.encode(args.x, args.y)
        print('rank', r)
        for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            u, v = args.x+dx, args.y+dy
            if 0 <= u < grid.width and 0 <= v < grid.height:
                mask = r ^ grid.encode(u, v)
                print((u, v), 'changed sites', [i for i in range(336) if mask >> i & 1])
