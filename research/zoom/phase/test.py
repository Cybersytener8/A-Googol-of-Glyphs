"""Supplementary regression checks. The finite proofs are in the other programs."""
from random import Random
import reader as L
from verify import naf

if not __debug__:
    raise RuntimeError("enable assertions")


def gray(x):
    return x^(x>>1)


def offset_check():
    # Histogram of the fraction reaching at least eight over a full low-bit period.
    counts = []
    for gap in range(1,1024):
        if 2*len(naf(gap))-gap%2 < 8:
            continue
        hits = sum((gray(t)^gray(t+gap)).bit_count()>=8 for t in range(1024))
        counts.append(hits)
        assert hits>=64
    print('Small high-cost gaps',len(counts),'minimum hits per 1024 shifts',min(counts))


def queries():
    rng = Random(1205)
    n = 10**12
    pairs = [((999999,0),(1000000,0)),((0,0),(1,0)),((n-1,n-1),(n-1,n-2))]
    for j in range(1,12):
        x = rng.randrange(1,n//10**j)*10**j
        y = rng.randrange(n)
        pairs += [((x-1,y),(x,y)), ((y,x-1),(y,x))]
    for u,v in pairs:
        a,b = L.query(xy=u), L.query(xy=v)
        for r,p in ((a,u),(b,v)):
            assert 0<=r<n*n and L.query(rank=r)==p
            assert r//L.B0 == L.axis(L.rx,p[0]//100000)+L.axis(L.ry,p[1]//100000)
        q = b//L.B0-a//L.B0
        if q:
            assert b-a==L.target(q)
        assert 0<L.base.worst(abs(b-a))<=8
    print('Neighbour pairs',len(pairs),'round trips',2*len(pairs))
    t=47573952694453306624
    a,b=(L.encode(x,0,t) for x in (999999,1000000))
    assert (a^b).bit_count()==8 and L.decode(a,t)==(999999,0)
    print('Example offset',t,'cost',(a^b).bit_count())


if __name__ == '__main__':
    offset_check()
    queries()
