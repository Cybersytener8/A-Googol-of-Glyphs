"""Read certified layouts, with zero-based coordinates. Run verify.py first."""
from pathlib import Path
import random


class Layout:
    def __init__(self, d):
        if not 1 <= d <= 8:
            raise ValueError("depth must lie in 1..8")
        source = next(k for k in (1, 3, 4, 7, 8) if k >= d)
        data = Path(__file__).with_name(f"d{source}.txt").read_text().splitlines()
        height, a, b, size = map(int, data[0].split())
        self.rules = []
        for line in data[1:]:
            it = iter(map(int, line.split()))
            self.rules.append(list(zip(it, it)))
        # Restrict to the first spatial child on both axes and drop high digits.
        for _ in range(height - d):
            a, b = self.rules[a][0][1], self.rules[b][0][1]
        self.roots = a, b
        self.side = 10**d
        self.depth = d

    def rank(self, x, y):
        if not (0 <= x < self.side and 0 <= y < self.side):
            raise ValueError("outside grid")
        a, b = self.roots
        r = 0
        for k in reversed(range(self.depth)):
            u, a = self.rules[a][x // 10**k % 10]
            v, b = self.rules[b][y // 10**k % 10]
            r = 100*r + u + v
        return r

    def cell(self, rank):
        if not 0 <= rank < self.side**2:
            raise ValueError("outside catalogue")
        a, b = self.roots
        x = y = 0
        for k in reversed(range(self.depth)):
            slot = rank // 100**k % 100
            i, j, a, b = next((i, j, p, q)
                              for i, (u, p) in enumerate(self.rules[a])
                              for j, (v, q) in enumerate(self.rules[b])
                              if u + v == slot)
            x, y = 10*x+i, 10*y+j
        return x, y

    def encode(self, x, y, offset=0):
        if offset < 0:
            raise ValueError("negative offset")
        v = offset + self.rank(x, y)
        return v ^ (v >> 1)

    def decode(self, word, offset=0):
        if word < 0 or offset < 0:
            raise ValueError("negative argument")
        shift = 1
        while word >> shift:
            word ^= word >> shift
            shift *= 2
        return self.cell(word - offset)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    rng = random.Random(101)
    for d, bound in enumerate((3, 4, 4, 5, 6, 6, 6, 8), 1):
        layout = Layout(d)
        n = layout.side
        ranks = range(n*n) if d <= 2 else [0, n*n-1]+[rng.randrange(n*n) for _ in range(2000)]
        for r in ranks:
            x, y = layout.cell(r)
            assert layout.rank(x, y) == r
            t = rng.getrandbits(333)
            w = layout.encode(x, y, t)
            assert layout.decode(w, t) == (x, y)
            for a, b in ((x+1, y), (x, y+1)):
                if max(a, b) < n:
                    assert (w ^ layout.encode(a, b, t)).bit_count() <= bound
            for j in range(d+1):
                h = 10**j
                a, b = x//h*h, y//h*h
                assert layout.rank(a, b)//(h*h) == r//(h*h)
        print(f"depth {d}: {len(ranks)} round trips passed")
