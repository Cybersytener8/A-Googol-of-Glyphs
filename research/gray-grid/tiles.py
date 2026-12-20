from collections import Counter
from query import Layout
from math import factorial,prod
from pathlib import Path

layout=Layout(7)
cells=tuple(i for i in range(100) if 1<=i%10<=8 and 1<=i//10<=8)
def leaves(root):
    freq=Counter({root:1})
    for layer in range(6):
        new=Counter()
        for rule,count in freq.items():
            for digit,child in layout.rules[rule]:
                new[child]+=count
        freq=new
    out=Counter()
    for rule,n in freq.items():
        assert all(child==-1 for _,child in layout.rules[rule])
        out[tuple(t for t,_ in layout.rules[rule])]+=n
    assert sum(out.values())==10**6
    return sorted(out.items())

def templates():
    left,right=map(leaves,layout.roots)
    for x,n in left:
        for y,m in right:
            yield tuple(a+b for b in y for a in x),n*m

if __name__=='__main__':
    for a,n in templates(): print(*a)

def read_certificates():
    lines=Path(__file__).with_name('groups.txt').read_text().splitlines()
    for (a,n),line in zip(templates(),lines,strict=True):
        row=list(map(int,line.split()))
        if len(row)!=128: raise ValueError('invalid certificate length')
        ref=list(a)
        labels=row[64:]
        for i,v in zip(cells,row[:64]):ref[i]=v
        groups=[tuple(i for i,j in zip(cells,labels) if j==k) for k in sorted(set(labels))]
        yield a,n,tuple(ref),groups

def arrangements(groups):
    return prod(factorial(len(g)) for g in groups)

def unrank(ref,groups,z):
    if z<0:raise ValueError('negative payload')
    out=list(ref)
    for g in groups:
        pool=[ref[i] for i in g]
        for i in g:
            z,j=divmod(z,len(pool))
            out[i]=pool.pop(j)
    if z:raise ValueError('payload too large')
    return tuple(out)

def rank(ref,groups,order):
    if len(order)!=100 or any(order[i]!=ref[i] for i in range(100) if i not in cells):
        raise ValueError('bad frame')
    z=0
    factor=1
    for g in groups:
        pool=[ref[i] for i in g]
        for i in g:
            j=pool.index(order[i])
            z+=factor*j
            factor*=len(pool)
            pool.pop(j)
    return z

from functools import cache
@cache
def table():
    return {a:(ref,groups) for a,n,ref,groups in read_certificates()}

def locate(x,y):
    if not 0<=x<10**6 or not 0<=y<10**6:raise ValueError('bad coordinates')
    r=[layout.rank(10*x+i%10,10*y+i//10) for i in range(100)]
    return min(r),*table()[tuple(v%100 for v in r)]

def capacity(x,y):
    return (arrangements(locate(x,y)[2]).bit_length()-1)//8

def encode(x,y,data,t=0):
    base,ref,groups=locate(x,y)
    if len(data)!=(arrangements(groups).bit_length()-1)//8 or t<0:
        raise ValueError('expected capacity(x,y) bytes and nonnegative shift')
    values=unrank(ref,groups,int.from_bytes(data,'big'))
    return tuple(v^(v>>1) for v in (base+t+u for u in values))

def ungray(word):
    if word<0:raise ValueError('negative word')
    shift=1
    while word>>shift:
        word^=word>>shift
        shift*=2
    return word

def decode(x,y,words,t=0):
    base,ref,groups=locate(x,y)
    if t<0:raise ValueError('negative shift')
    z=rank(ref,groups,[ungray(w)-base-t for w in words])
    return z.to_bytes((arrangements(groups).bit_length()-1)//8,'big')
