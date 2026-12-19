"""Full small grids, partial large grids, and independent checks of distances."""
from layout import Level,period,bad,encode,decode,query
from collections import Counter
from random import Random
if not __debug__:raise RuntimeError("enable assertions")
rng=Random(20261219)

def line(i,w):
    while i%10==0:
        i//=10
        w*=100
    return period(w)

def test(d,steps):
    g={(0,0):0}
    for level in range(steps):
        w=100**(d-level)
        n=10**level
        h=w//100
        lines={i:line(i,w) for i in range(1,n)}
        L=Level(n,w,g,[lines,lines])
        out={}
        for (x,y),start in g.items():
            m=L.tile(x,y)
            assert sorted(m.values())==list(range(100))
            for k,s in m.items():
                a=start+s*h
                out[x*10+k%10,y*10+k//10]=a
                if h>1:
                    for off in (1,10):
                        if k>=off and (off==10 or k%10):
                            assert not bad(a,start+m[k-off]*h,h)
        g=out
        assert len(g)==100*n*n
    if d>steps:
        print('verified levels',steps,'at d',d)
        return
    hist=Counter()
    for (x,y),a in g.items():
        for dx,dy in ((1,0),(0,1)):
            if x<dx or y<dy:continue
            b=g[x-dx,y-dy]
            assert (a-b)%line(x if dx else y,1)==0
            hist[((a^(a>>1))^(b^(b>>1))).bit_count()]+=1
    assert max(hist)<=8 and sum(hist.values())==2*10**d*(10**d-1)
    for _ in range(8):
        c=rng.randrange(10**d),rng.randrange(10**d)
        assert query(d,xy=c)==g[c] and query(d,rank=g[c])==c
    print('all edges',d,sorted(hist.items()),'mean',sum(a*b for a,b in hist.items())/sum(hist.values()))

for d in (1,2,3,6,50):test(d,min(d,3))
def distance(a,b):
    z=a^b
    return (z^(z>>1)).bit_count()
a,b=558617152654,558617861262
assert distance(a,b)==10
u,v=[query(6,xy=(530899,y)) for y in (550099,550100)]
print('d=6 earlier distance',distance(a,b),'revised ranks',u,v,'distance',distance(u,v))
assert distance(u,v)<=8
for d in (6,13,50):
    n=10**d
    costs=[]
    for k in sorted(set([0,1,2,d//2,d-2,d-1])):
        x=rng.randrange(1,n//10**k)*10**k
        y=rng.randrange(n)
        a,b=encode(d,x-1,y),encode(d,x,y)
        assert decode(d,a)==(x-1,y) and decode(d,b)==(x,y)
        costs.append((a^b).bit_count())
    assert max(costs)<=8
    print('d',d,'sample costs',costs)
