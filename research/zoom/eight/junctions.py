"""Stress legal local allocations on deliberately shuffled input intervals.

These synthetic inputs exercise geometry only. They need not satisfy the
forbidden-neighbour rule at earlier levels and do not certify whole layouts.
"""
from random import Random
from collections import Counter
from layout import Level
if not __debug__:raise RuntimeError("enable assertions")
rng=Random(200123)
stats=Counter()

def period(h):
    p=1
    while p*200<=67*h:p*=2
    return p

def examine(power):
    W=100**power
    P=period(W)
    h=W//100
    p=period(h)
    # Shuffle the assignment to 100 siblings, using a translated rank range.
    ranks=list(range(100))
    rng.shuffle(ranks)
    origin=rng.randrange(10**12)*100*W
    g={(i%10,i//10):origin+v*W for i,v in enumerate(ranks)}
    rows={i:P for i in range(1,10)}
    level=Level(10,W,g,(rows,rows))
    grid={}
    order=list(g)
    rng.shuffle(order)
    for c in order:
        m=level.tile(*c)
        assert sorted(m.values())==list(range(100))
        for k,v in m.items():grid[10*c[0]+k%10,10*c[1]+k//10]=g[c]+v*h
    # Find all relative shifts by inspecting the three multiples around floor.
    def offset(a,b):
        lo=(a-b)//P
        options=[b+j*P-a for j in range(lo-1,lo+2) if abs(b+j*P-a)<h]
        assert len(options)==1
        return options[0]
    def pair(a,b):
        t=offset(a,b)
        return max(a,a+t),h-abs(t)
    short=set()
    for flip in [False,True]:
        at=lambda x,y:grid[y,x] if flip else grid[x,y]
        for i in range(10,100,10):
            pairs=[]
            for j in range(100):
                start,A=pair(at(i-1,j),at(i,j))
                pairs.append((start,A))
                assert 4*A>=h
                if j%10 not in (0,9):assert 2*A>=h
                if 3*A<h:
                    for c in ((i-1,j),(i,j)):
                        key=c[::-1] if flip else c
                        assert key not in short
                        short.add(key)
                    stats['short']+=1
                stats['inherited pairs']+=1
            for j in range(1,100):
                if j%10==0:continue
                L=(4 if j%10 in (1,9) else 14)*(h//100)
                a,A=pairs[j-1]
                b,B=pairs[j]
                # The ranges for window starts must meet after a multiple of p.
                bottom=a-(b+B-L)
                top=a+A-L-b
                assert -((-bottom)//p)<=top//p
                stats['mixed junctions']+=1
    for i in range(10,100,10):
        for j in range(10,100,10):
            a=grid[i-1,j-1]
            shifts=[offset(a,grid[x,y]) for x in [i-1,i] for y in [j-1,j]]
            assert 4*(max(shifts)-min(shifts))<=3*h
            stats['four old sides']+=1
    # A second allocation uses the inherited lines above. Restrict this
    # implementation check to selected interior and boundary squares.
    rows={i:P if i%10==0 else p for i in range(1,100)}
    next_level=Level(100,h,grid,(rows,rows))
    for i in range(10,100,10):
        j=rng.randrange(1,10)*10
        for a in (-2,-1,0,1):
            for b in (-2,-1,0,1):
                m=next_level.tile(i+a,j+b)
                assert sorted(m.values())==list(range(100))
                stats['second stage tiles']+=1
for power in list(range(2,51))+[63,100,125,150]:
    examine(power)
print('shuffled scenarios',53)
for k in sorted(stats):print(k,stats[k])
