from collections import Counter
from certified import Board,line
from layout import Level,distance
from random import Random
if not __debug__:raise RuntimeError("enable assertions")
rng=Random(2419)
for d in range(1,6):
    board=Board(d)
    n=board.n
    if d<=3:
        lines={i:line(i) for i in range(1,n)}
        g={(x,y):100*board.block(x,y) for y in range(n) for x in range(n)}
        L=Level(n,100,g,(lines,lines))
        final={}
        for (x,y),a in g.items():
            m=L.tile(x,y)
            assert sorted(m.values())==list(range(100))
            for i,s in m.items():final[x*10+i%10,y*10+i//10]=a+s
        hist=Counter()
        assert len(set(final.values()))==100**d
        for (x,y),a in final.items():
            for dx,dy in [(1,0),(0,1)]:
                if x<dx or y<dy:continue
                b=final[x-dx,y-dy]
                hist[distance(a,b)]+=1
        assert max(hist)<=6 and sum(hist.values())==20*n*(10*n-1)
        print(d,sorted(hist.items()),sum(k*v for k,v in hist.items())/sum(hist.values()))
    samples=0
    for j in range(80):
        x,y=rng.randrange(n*10),rng.randrange(n*10)
        if j<20:
            x=10*rng.randrange(n)
            y=10*rng.randrange(n)
        z=board.encode(x,y)
        assert board.decode(z)==(x,y)
        if d<=3:assert board.rank(x,y)==final[x,y]
        if x:assert (z^board.encode(x-1,y)).bit_count()<=6
        if y:assert (z^board.encode(x,y-1)).bit_count()<=6
        samples+=1
    print('depth',d,'round trips',samples)
for d,x,y in ((4,1,4),(5,9,7)):
    board=Board(d)
    assert (board.encode(x-1,y)^board.encode(x,y)).bit_count()==6
    print('witness',d,(x-1,y),(x,y),board.rank(x-1,y),board.rank(x,y))
