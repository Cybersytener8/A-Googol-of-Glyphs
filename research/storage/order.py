"""Store a payload by permuting the interior of one certified d7 tile.

Cells and rank words are listed in row-major spatial order, with x fastest.
The decoder knows the tile coordinate and common offset. No error correction.
"""
from functools import lru_cache
from math import factorial, prod
from pathlib import Path
import importlib.util

path = Path(__file__).resolve().parents[1]/'zoom'/'additive'/'query.py'
spec = importlib.util.spec_from_file_location('additive_layout', path)
layout = importlib.util.module_from_spec(spec)
spec.loader.exec_module(layout)
grid = layout.Layout(7)
BAD = {43,45,51,53,75,77,83,85,86,87,89,90,91,93,99}
BAN = [sum(1 << v for v in range(100) if abs(v-u) in BAD) for u in range(100)]
INTERIOR = tuple(i for i in range(11,89) if i%10 not in (0,9))


def partition(a, order):
    """Grow one group at a time. Bit v in bans[i] forbids v next to site i."""
    bans = [BAN[t] for t in a]
    remaining = list(order)
    groups = []
    while remaining:
        rest, group = [], []
        internal = False
        blocked = values = forbidden = 0
        for i in remaining:
            b = 1 << a[i]
            nearby = bans[i+1] | bans[i-1] | bans[i+10] | bans[i-10]
            if b & blocked or values & nearby:
                rest.append(i)
                continue
            touch = internal or any(abs(z-i) in (1,10) for z in group)
            if touch and (values | b) & (forbidden | BAN[a[i]]):
                rest.append(i)
                continue
            internal = touch
            group.append(i)
            forbidden |= BAN[a[i]]
            values |= b
            blocked |= nearby
            for j in group:
                bans[j] = forbidden
            if internal:
                blocked |= forbidden
        if not group:
            raise ValueError('invalid base tile')
        remaining = rest
        groups.append(tuple(group))
    return tuple(groups)


def count(groups):
    return prod(factorial(len(g)) for g in groups)


@lru_cache(maxsize=4096)
def scheme(a):
    orders = (INTERIOR, sorted(INTERIOR,key=lambda i:a[i]),
              sorted(INTERIOR,key=lambda i:-a[i]), sorted(INTERIOR,key=lambda i:i%10),
              sorted(INTERIOR,key=lambda i:abs(99-2*a[i])),
              sorted(INTERIOR,key=lambda i:(i+i//10)%2))
    return max((partition(a,order) for order in orders),key=count)


def template(x,y):
    if not 0 <= x < 10**6 or not 0 <= y < 10**6:
        raise ValueError('tile outside grid')
    r = [grid.rank(x*10+i%10,y*10+i//10) for i in range(100)]
    return min(r), tuple(t%100 for t in r)


def permute(a,number):
    if number < 0:
        raise ValueError('negative payload')
    out = list(a)
    for g in scheme(a):
        pool = [a[i] for i in g]
        for i in g:
            number,j = divmod(number,len(pool))
            out[i] = pool.pop(j)
    if number:
        raise ValueError('insufficient capacity')
    return out


def recover(a,values):
    if len(values)!=100 or any(values[i]!=a[i] for i in range(100) if i not in INTERIOR):
        raise ValueError('tile frame changed')
    total, factor = 0, 1
    for g in scheme(a):
        pool = [a[i] for i in g]
        for i in g:
            j = pool.index(values[i])
            total += factor*j
            factor *= len(pool)
            pool.pop(j)
    return total


def inverse_gray(v):
    if v < 0:
        raise ValueError('negative word')
    k = 1
    while v >> k:
        v ^= v >> k
        k *= 2
    return v


def capacity(x,y):
    """Number of whole bytes available at the given tile."""
    _,a = template(x,y)
    return (count(scheme(a)).bit_length()-1)//8


def encode(x,y,data,offset=0,*,variable=False):
    """Use ten bytes by default or capacity(x,y) in variable mode."""
    if len(data)!=(capacity(x,y) if variable else 10) or offset<0:
        raise ValueError('wrong block size or negative offset')
    start,a = template(x,y)
    values = permute(a,int.from_bytes(data,'big'))
    return [r^(r>>1) for r in (start+offset+t for t in values)]


def decode(x,y,words,offset=0,*,variable=False):
    if offset<0:
        raise ValueError('negative offset')
    start,a = template(x,y)
    values = [inverse_gray(w)-offset-start for w in words]
    return recover(a,values).to_bytes(capacity(x,y) if variable else 10,'big')


if __name__=='__main__':
    payload = 'Дырки'.encode()
    words = encode(0,0,payload)
    print('Second row of encoded tile', words[10:20])
    print('Recovered text', decode(0,0,words).decode())
