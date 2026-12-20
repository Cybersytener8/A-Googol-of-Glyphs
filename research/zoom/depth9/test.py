"""Reader regression tests and a direct check on an extracted small square."""
from random import Random
from collections import Counter
from pathlib import Path
import lzma
import layout as L
from verify import cost

if not __debug__:
    raise RuntimeError('enable assertions')

rng = Random(20261220)
n = L.SIDE
samples = [(rng.randrange(n), rng.randrange(n)) for _ in range(5000)]
for k in range(1, 9):
    for u in (-1, 0, 1):
        for v in (-1, 0, 1):
            samples.append((10**k+u, 10**k+v))
for x in (0, 4, 5, 9, 10, n-1):
    for y in (0, 4, 5, 9, 10, n-1):
        samples.append((x,y))
for x, y in samples:
    r = L.rank(x,y)
    assert L.cell(r) == (x,y)
    t = rng.getrandbits(333)
    word = L.encode(x, y, t)
    assert L.decode(word,t) == (x,y)
    for u,v in ((x+1,y), (x,y+1), (x-1,y), (x,y-1)):
        if min(u,v)>=0 and max(u,v)<n:
            assert (word ^ L.encode(u,v,t)).bit_count() <= cost(r-L.rank(u,v)) <= 6
    k = 10**rng.randrange(10)
    assert r//(k*k) == L.rank(x//k*k,y//k*k)//(k*k)
assert (L.encode(99,0)^L.encode(100,0)).bit_count() == 6
print('Round trips',len(samples),'and six-bit example passed')
for f in ('trees.txt','patterns.txt'):
    data = Path(__file__).with_name(f).read_bytes()
    packed = lzma.compress(data)
    assert lzma.decompress(packed)==data
    print(f, 'bytes',len(data),'XZ',len(packed))

# Restrict the reader to the first 3 by 3 blocks, including virtual borders.
# Reconstruct the edge histogram once by multiplicity and once cell by cell.
from audit import contexts, audit
from contextlib import redirect_stdout
from io import StringIO


def small(root):
    a = [L.axis(root, i) for i in range(3)]
    g = [0]+[100*(v-u)+l-r for ((u,_,r),(v,l,_)) in zip(a,a[1:])]+[0]
    return contexts(Counter(((l,r),g[i],g[i+1]) for i,(_,l,r) in enumerate(a)))


with redirect_stdout(StringIO()):
    expected = audit(small(L.rx), small(L.ry), 300)
old = L.TILES
try:
    L.TILES = 30
    L.tile.cache_clear()
    direct = Counter()
    for y in range(300):
        row = [L.rank(x,y) for x in range(300)]
        direct.update(cost(a-b) for a,b in zip(row,row[1:]))
        if y:
            direct.update(cost(a-b) for a,b in zip(row,prev))
        prev = row
    assert expected == direct
    print('Direct histogram cross-check',sum(direct.values()),'edges')
finally:
    L.TILES = old
    L.tile.cache_clear()
