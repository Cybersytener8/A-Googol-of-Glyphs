"""Random access for the counterexample. The reader defaults to depth 12."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('shift_layout', ROOT.parent/'shift'/'layout.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
B0 = 10**10
DEN = 10**16
N = 10**7
lines = (ROOT/'trees.txt').read_text().splitlines()
depth, rx, ry, size = map(int, lines[0].split())
rules = []
for line in lines[1:]:
    it = iter(map(int, line.split()))
    rules.append(tuple(zip(it, it)))


def axis(root, i):
    value = 0
    for digit in f'{i:07d}':
        a, root = rules[root][int(digit)]
        value = 100*value+a
    return value


def unpair(r):
    x = y = 0
    p, q = rx, ry
    for j in range(6, -1, -1):
        d = r//100**j % 100
        i, h, p, q = next((i, h, a, b)
                          for i, (u, a) in enumerate(rules[p])
                          for h, (v, b) in enumerate(rules[q]) if u+v == d)
        x, y = 10*x+i, 10*y+h
    return x, y


def target(q):
    """Sum of at most four signed powers, rounded at the reference scale."""
    total = 0
    for _ in range(4):
        gap = B0*q-total
        if not gap:
            break
        p = 1 << (abs(gap).bit_length()-1)
        if 2*abs(gap) > 3*p:
            p *= 2
        total += p if gap > 0 else -p
    return total


def exponent(B):
    m = B.bit_length()-B0.bit_length()
    if m < 0 or abs(B-(B0 << m))*DEN > (B0 << m):
        raise ValueError("block size outside the certified interval")
    return m


def virtual(root, indices, B, m):
    # A local origin suffices because translating all starts has no effect.
    values = {}
    for i in indices:
        r = axis(root,i)
        if i == indices.start:
            values[i] = 0
        else:
            q = r-prev
            values[i] = values[i-1]+B*q-(target(q) << m)
        prev = r
    return values


def initial(x,y,B,m):
    xs, ys = (base.box(z,N,base.R) for z in (x,y))
    X = virtual(rx,xs,B,m)
    Y = virtual(ry,ys,B,m)
    starts = {(i,j): X[i]+Y[j] for i in xs for j in ys}
    P = 1 << (B.bit_length()+1)
    lines = [{i:P for i in range(a.start+1,a.stop)} for a in (xs,ys)]
    return base.Level(N,B,starts,lines)


def query(*,xy=None,rank=None,k=5):
    """Supply a coordinate pair or one raw rank. k counts free levels."""
    if not isinstance(k,int) or k < 5 or (xy is None)==(rank is None):
        raise ValueError('supply k >= 5 and either xy or rank')
    h = 10**k
    B = h*h
    m = exponent(B)
    if xy is not None:
        if len(xy)!=2 or not all(isinstance(i,int) and 0<=i<N*h for i in xy):
            raise ValueError('invalid cell')
        x,y = (i//h for i in xy)
        prefix = axis(rx,x)+axis(ry,y)
    else:
        if not isinstance(rank,int) or not 0<=rank<N*N*B:
            raise ValueError('invalid rank')
        prefix = rank//B
        x,y = unpair(prefix)
    level = initial(x,y,B,m)
    delta = prefix*B-level.starts[x,y]
    while h > 1:
        tiles = level.tile(x,y)
        h //= 10
        if xy is not None:
            i = xy[0]//h%10+10*(xy[1]//h%10)
        else:
            desired = (rank-delta-level.starts[x,y])//level.h
            i = next(i for i,v in tiles.items() if v==desired)
        start = level.starts[x,y]+tiles[i]*level.h
        x,y = 10*x+i%10,10*y+i//10
        if h>1:
            level = level.descend(x,y)
    return start+delta if xy is not None else (x,y)


def encode(x,y,offset=0,k=5):
    if offset<0:
        raise ValueError('negative offset')
    v = query(xy=(x,y),k=k)+offset
    return v^(v>>1)


def decode(word,offset=0,k=5):
    if word<0 or offset<0:
        raise ValueError('negative word or offset')
    s=1
    while word>>s:
        word ^= word>>s
        s *= 2
    return query(rank=word-offset,k=k)
