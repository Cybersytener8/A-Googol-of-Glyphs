"""Supplementary regression checks, separate from the Hall certificate."""
from collections import Counter
from random import Random
from layout import Level, period, query, encode, decode, worst, forbidden, complete, path
if not __debug__:
    raise RuntimeError("enable assertions")
rng=Random(20261219)


def line(i,w):
    while i%10==0:
        i//=10
        w*=100
    return period(w)


def small(d):
    g={(0,0):0}
    for j in range(d):
        n=10**j
        w=100**(d-j)
        lines={i:line(i,w) for i in range(1,n)}
        level=Level(n,w,g,[lines,lines])
        out={}
        for (x,y),a in g.items():
            m=level.tile(x,y)
            assert sorted(m.values())==list(range(100))
            for k,v in m.items():
                out[10*x+k%10,10*y+k//10]=a+w//100*v
        g=out
    hist=Counter()
    for (x,y),a in g.items():
        for dx,dy in ((1,0),(0,1)):
            if x<dx or y<dy:
                continue
            gap=abs(a-g[x-dx,y-dy])
            assert gap%line(x if dx else y,1)==0
            hist[worst(gap)]+=1
    assert sum(hist.values())==2*n*10*(n*10-1) and max(hist)<=8
    for _ in range(5):
        c=rng.randrange(n*10),rng.randrange(n*10)
        assert query(d,xy=c)==g[c] and query(d,rank=g[c])==c
    print("depth",d,"edgewise maxima over offsets",sorted(hist.items()),flush=True)


def load_test():
    per=[i for i in range(100) if i%10 in (0,9) or i//10 in (0,9)]
    for i in range(2000):
        h=100**rng.randrange(2,300)
        F=forbidden(h)
        m=dict(zip(per,rng.sample(range(100),36)))
        complete(m,F)
        assert sorted(m.values())==list(range(100))
        for j in range(100):
            if j in per:
                continue
            assert all(abs(m[j]-m[j+k]) not in F for k in (-10,-1,1,10))
        if F:
            M = rng.randrange(81,101)
            pool=rng.sample(range(M),M-56)
            chain=path(pool,pool[0],pool[1],M,F,None)
            assert len(set(chain))==len(chain)==8 and set(chain)<=set(pool)
            assert chain[0]==pool[0] and chain[-1]==pool[1]
            assert all(abs(a-b) not in F for a,b in zip(chain,chain[1:]))
    print("2000 arbitrary perimeters passed",flush=True)


for delta in range(1,513):
    z=[i^(i+delta) for i in range(2048)]
    assert max((a^(a>>1)).bit_count() for a in z)==worst(delta)
print("offset formula checked for 512 gaps",flush=True)
load_test()
for depth in (1,2,3):
    small(depth)
for d in (4,6,13,50):
    n=10**d
    costs=[]
    for k in sorted({0,1,2,d//2,d-2,d-1}):
        x=rng.randrange(1,n//10**k)*10**k
        y=rng.randrange(n)
        a,b=query(d,xy=(x-1,y)),query(d,xy=(x,y))
        costs.append(worst(abs(a-b)))
        assert 0<costs[-1]<=8
    off = 2**(8*d)+17
    word = encode(d,n//2,n//3,off)
    assert decode(d,word,off)==(n//2,n//3)
    print('depth',d,'sample bounds',costs,'inverse ok',flush=True)
