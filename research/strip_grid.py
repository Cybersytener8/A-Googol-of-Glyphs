"""Note 06: reversible exact-prefix layout by two simultaneous reversals.

Example: python3 research/strip_grid.py 14 step 0 16382
The first argument is k. Width = 10**k, height = 10**(k+1).
Small cases use direct_grid.py. Python 3.10+, standard library only.
"""
import argparse


def gray(i):
    return i ^ (i >> 1)


def ungray(g):
    shift = 1
    while shift < g.bit_length():
        g ^= g >> shift
        shift *= 2
    return g


class Reversal:
    """Transform the Gray order on [0,D) into its reverse, one bit per round."""
    def __init__(self, D):
        if D < 0:
            raise ValueError("negative prefix length")
        self.D = D
        self.v = (D & -D).bit_length()-1 if D else 0
        self.b = (D-1).bit_length() if D else 0
        self.first = int(self.v > 0)
        self.rounds = self.first + max(0, 2*(self.b-self.v)-1)

    def _phase(self, time):
        """Only for the L and M states, after any initial toggle."""
        t = time-self.first
        return self.v+1+t//2, t % 2 == 0

    def encode(self, i, time):
        if i < 0 or time < 0:
            raise ValueError("negative index or time")
        if i >= self.D or time == 0:
            return gray(i)
        if time >= self.rounds:
            return gray(self.D-1-i)
        if self.first and time == 1:
            return gray(i) ^ (1 << (self.v-1))
        k, pending = self._phase(time)
        j = self.D-1-i
        mask = (1 << k)-1
        top = 1 << (k-1)
        # Complete k-bit state with the high Gray orientation of the last block.
        low = gray(j & mask) ^ ((self.D >> 1) & top)
        if pending:
            low ^= ((j ^ self.D) & top) >> 1
        return (gray(i) & ~mask) | low

    def decode(self, word, time):
        if word < 0 or time < 0:
            raise ValueError("negative word or time")
        idx = ungray(word)
        if idx >= self.D or time == 0:
            return idx
        if time >= self.rounds:
            return self.D-1-idx
        if self.first and time == 1:
            return ungray(word ^ (1 << (self.v-1)))
        k, pending = self._phase(time)
        mask = (1 << k)-1
        top = 1 << (k-1)
        low = (word & mask) ^ ((self.D >> 1) & top)
        if pending:
            low ^= ((low ^ self.D) & top) >> 1
        tail = ungray(low)
        return (idx & ~mask) | ((self.D-1-tail) & mask)


class StripGrid:
    """Internal coordinates have the long, subdivided side first.

    The dimensions before optional transposition are 2*A*X and B*Y.
    A and B are powers of two. Adjacent strips have opposite time directions.
    """
    def __init__(self, X, Y, A, B, transpose=False):
        if min(X, Y, A, B) < 1 or A & (A-1) or B & (B-1):
            raise ValueError("positive dimensions and power-of-two A,B required")
        self.X, self.Y, self.A, self.B = X, Y, A, B
        self.R = X*Y
        self.paths = Reversal(self.R), Reversal(self.R-Y)
        self.rounds = max(p.rounds for p in self.paths)
        if self.rounds >= A:
            raise ValueError(f"{A} positions cannot fit {self.rounds} transitions")
        self.transpose = transpose
        self.width, self.height = (B*Y, 2*A*X) if transpose else (2*A*X, B*Y)

    @classmethod
    def decimal(cls, k):
        if k < 1:
            raise ValueError("k must be positive")
        return cls(5**(k+1), 5**k, 1 << k, 1 << k, True)

    def encode(self, x, y):
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("coordinates outside rectangle")
        if self.transpose:
            x, y = y, x
        strip, local = divmod(x, self.A)
        pair, side = divmod(strip, 2)
        time = local if side else self.A-1-local
        row, offset = divmod(y, self.B)
        if row & 1:
            offset = self.B-1-offset
        code = self.paths[side].encode(pair*self.Y+row, time) ^ (self.R >> 1)
        return ((2*code+side)*self.A+gray(time))*self.B + gray(offset)

    def decode(self, label):
        if not 0 <= label < self.width*self.height:
            raise ValueError("rank outside prefix")
        rest, within = divmod(label, self.B)
        rest, time_word = divmod(rest, self.A)
        code, side = divmod(rest, 2)
        time, offset = ungray(time_word), ungray(within)
        index = self.paths[side].decode(code ^ (self.R >> 1), time)
        pair, row = divmod(index, self.Y)
        if row & 1:
            offset = self.B-1-offset
        x = (2*pair+side)*self.A+(time if side else self.A-1-time)
        y = row*self.B+offset
        return (y, x) if self.transpose else (x, y)


def small_grid(k):
    """Three finite certificates using the row rule of Note 03."""
    from bisect import bisect_left
    if __package__:
        from .direct_grid import Grid
    else:
        from direct_grid import Grid

    if k == 1:
        m, n, W, B, shift = 5, 100, 4, 4, 0
        counts = [1]
    elif k == 3:
        m, n, W, B, shift = 625, 1000, 512, 8, 8
        counts = [1 if p in range(0, 45, 3) else 2 for p in range(64)]
    elif k == 4:
        m, n, W, B, shift = 625, 100000, 512, 32, 352
        counts = [7]*15 + [8]
    else:
        raise ValueError("available exponents are 1, 3, 4 and every k >= 6")
    spikes = sorted(p*B + 4*r+3 for p, count in enumerate(counts)
                    for r in range(count))
    C, R = divmod(m*n, W)

    class Order:
        @staticmethod
        def name(i):
            return gray((i-shift) % W) ^ (R >> 1)

        @staticmethod
        def index(word):
            return (ungray(word ^ (R >> 1)) + shift) % W

    class SmallGrid(Grid):
        def __init__(self):
            self.m, self.n, self.W, self.C = m, n, W, C
            self.order = Order()
            self.ax, self.ay = (k+1 if k == 3 else k), 0
            self.width, self.height = m << self.ax, n

        def H(self, z):
            periods, tail = divmod(z, W)
            return periods*len(spikes) + bisect_left(spikes, tail)

    class Transposed(SmallGrid):
        def __init__(self):
            super().__init__()
            self.width, self.height = self.height, self.width

        def encode(self, x, y):
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError("outside rectangle")
            return (self.coarse(y >> self.ax, x) << self.ax) | (gray(y) % (1 << self.ax))

        def decode(self, label):
            if not 0 <= label < self.width*self.height:
                raise ValueError("outside prefix")
            hi, lo = divmod(label, 1 << self.ax)
            i, j = self.uncoarse(hi)
            return j, ungray((gray(i) << self.ax) | lo)

    return Transposed() if k == 3 else SmallGrid()


def decimal_grid(k):
    return small_grid(k) if k < 6 else StripGrid.decimal(k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('k', type=int, help='decimal exponent, k = 1, 3, 4 or >= 6')
    commands = parser.add_subparsers(dest='cmd', required=True)
    for cmd in ('step', 'encode'):
        sub = commands.add_parser(cmd)
        sub.add_argument('x', type=int)
        sub.add_argument('y', type=int)
    commands.add_parser('decode').add_argument('rank', type=int)
    commands.add_parser('info')
    args = parser.parse_args()
    try:
        grid = decimal_grid(args.k)
        if args.cmd == 'info':
            print('width, height:', grid.width, grid.height)
            if isinstance(grid, StripGrid):
                print('available rounds:', grid.A-1, 'used:', [p.rounds for p in grid.paths])
            else:
                print('chain certificate:', grid.W, 'chains')
        elif args.cmd == 'encode':
            print(grid.encode(args.x, args.y))
        elif args.cmd == 'decode':
            print(*grid.decode(args.rank))
        else:
            label = grid.encode(args.x, args.y)
            print('rank', label)
            for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
                x, y = args.x+dx, args.y+dy
                if 0 <= x < grid.width and 0 <= y < grid.height:
                    diff = label ^ grid.encode(x, y)
                    print((x, y), 'changed sites',
                          [i for i in range(diff.bit_length()) if diff >> i & 1])
    except ValueError as error:
        parser.error(str(error))
