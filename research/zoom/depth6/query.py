"""Random access to the certified depth-six layout in an output directory."""
from array import array
from functools import lru_cache
from mmap import mmap, ACCESS_READ
from pathlib import Path
import sys

from layout import Level, period


def line(i):
    w = 100
    while i % 10 == 0:
        i //= 10
        w *= 100
    return period(w)


class Board:
    side = 10**6
    count = 10**12

    def __init__(self, folder="."):
        root = Path(folder)
        self.ids = array('I', (root/'d6.bin').read_bytes())
        if sys.byteorder != 'little':
            self.ids.byteswap()
        if len(self.ids) != 10**6:
            raise ValueError('Invalid d6.bin')
        self.inv = array('I', [0]) * len(self.ids)
        for j, value in enumerate(self.ids):
            self.inv[value] = j
        self.tables = []
        for name, size in [('level4.bin', 10**8), ('level5.bin', 10**10)]:
            with (root/name).open('rb') as stream:
                data = mmap(stream.fileno(), 0, access=ACCESS_READ)
            if len(data) != size:
                raise ValueError(f'Invalid {name}')
            self.tables.append(data)

    def block(self, x, y):
        """Terminal tile index from tile coordinates."""
        i = 1000*(y//100) + x//100
        j = 10000*(y//10) + x//10
        a = self.tables[0][100*i + 10*(y//10%10) + x//10%10]-1
        b = self.tables[1][100*j + 10*(y%10) + x%10]-1
        return (self.ids[i]*100+a)*100+b

    def find(self, q):
        i = self.inv[q//10000]
        x, y = i%1000, i//1000
        for table, digit in zip(self.tables, [q//100%100, q%100]):
            k = table[100*i:100*i+100].index(digit+1)
            x, y = 10*x + k%10, 10*y + k//10
            i = 10000*y + x
        return x, y

    @lru_cache(maxsize=128)
    def tile(self, x, y):
        # Local event replay as in the earlier finite construction.
        n = self.side//10
        spans = [range(max(0,c-18), min(n,c+19)) for c in (x,y)]
        starts = {(i,j): 100*self.block(i,j) for j in spans[1] for i in spans[0]}
        lines = [{i:line(i) for i in range(r.start+1,r.stop)} for r in spans]
        m = Level(n, 100, starts, lines).tile(x,y)
        return tuple(m[k] for k in range(100))

    def rank(self, x, y):
        if not (0 <= x < self.side and 0 <= y < self.side):
            raise ValueError('outside grid')
        return 100*self.block(x//10,y//10) + self.tile(x//10,y//10)[10*(y%10)+x%10]

    def encode(self, x, y):
        r = self.rank(x,y)
        return r ^ (r>>1) ^ (self.count//2)

    def decode(self, word):
        if not 0 <= word < self.count:
            raise ValueError('outside label set')
        r = word ^ (self.count//2)
        shift = 1
        while shift < r.bit_length():
            r ^= r >> shift
            shift *= 2
        x, y = self.find(r//100)
        k = self.tile(x,y).index(r%100)
        return 10*x + k%10, 10*y + k//10


if __name__ == "__main__":
    import random
    if not __debug__:
        raise RuntimeError('enable assertions')
    board = Board()
    rng = random.Random(20261219)
    def test(x,y):
        word = board.encode(x,y)
        assert board.decode(word) == (x,y)
        return word

    for y in range(10):
        for x in range(9):
            a, b = test(x,y), test(x+1,y)
            if (a^b).bit_count() == 6:
                print("Six changes", (x,y), (x+1,y), "ranks", board.rank(x,y), board.rank(x+1,y))
                break
        else:
            continue
        break
    else:
        raise AssertionError('no witness in first tile')
    for d in range(6):
        w = 10**d
        for _ in range(20):
            x = w*rng.randrange(1, board.side//w)
            y = rng.randrange(board.side)
            assert 1 <= (test(x-1,y)^test(x,y)).bit_count() <= 6
            assert 1 <= (test(y,x-1)^test(y,x)).bit_count() <= 6
    for _ in range(100):
        word = rng.randrange(board.count)
        assert board.encode(*board.decode(word)) == word
    test(0,0)
    test(999999,999999)
    print("240 sampled edges, 100 inverse queries and both extreme corners passed.")
