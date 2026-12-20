"""Exact checks for the two rank paths and their dyadic target differences."""
from collections import Counter
from pool import interval_pool
import reader as R

if not __debug__:
    raise RuntimeError("enable assertions")


def naf(n):
    out = []
    p = 1
    while n:
        if n%2:
            sign = 2-n%4
            out.append(sign*p)
            n -= sign
        p *= 2
        n //= 2
    return out


def verify():
    assert (R.N,R.B0,R.DEN) == (10**7,10**10,10**16)
    assert R.size == len(R.rules) == len(R.lines)-1
    steps = {-1: ((), 0, 0, Counter())}
    for i, rule in enumerate(R.rules):
        assert len(rule)==10 and len(R.lines[i+1].split())==20
        D = tuple(sorted(a for a,_ in rule))
        assert len(set(D))==10 and D[0]==0 and D[-1]<100
        hist = Counter()
        for j,(u,child) in enumerate(rule):
            assert -1<=child<i
            seq,a,b,sub = steps[child]
            shift = u*100**len(seq)
            if j==0:
                lower,first = seq,a+shift
            else:
                assert lower==seq and a+shift!=last
                hist[abs(a+shift-last)] += 1
            hist.update(sub)
            last = b+shift
        assert sum(hist.values()) == 10**(len(lower)+1)-1
        steps[i] = lower+(D,),first,last,hist
    X,Y = (steps[r] for r in (R.rx,R.ry))
    assert len(X[0])==len(Y[0])==R.depth==7
    for A,B in zip(X[0],Y[0]):
        assert sorted(a+b for a in A for b in B)==list(range(100))
    hist = X[3]+Y[3]
    print('Rules', R.size, 'axis steps',sum(hist.values()),'distinct magnitudes',len(hist))
    errors = {}
    for q in hist:
        assert 0<q<10**14
        t = R.target(q)
        assert t>0 and R.target(-q)==-t and len(naf(t))<=4
        errors[q] = abs(t-R.B0*q)
        assert 100*errors[q] < 17*R.B0
        for sign in (-1,1):
            B = R.B0*(R.DEN+sign)
            assert 100*abs(B*q-t*R.DEN) < 18*B
    q = max(errors,key=errors.get)
    print('Maximum reference error',errors[q],'at',q)
    print('Both ends of the interval passed for every step.')
    bad = set(hist)-interval_pool()
    print('Seam lines excluded by the gap test',sum(hist[q] for q in bad))
    assert bad
    for root in (R.rx,R.ry):
        for i in range(R.N-1):
            g = R.axis(root,i+1)-R.axis(root,i)
            if abs(g) in bad:
                print('First excluded step on root',root,'from',i,'gap',g,'target',R.target(g))
                return


if __name__ == '__main__':
    verify()
