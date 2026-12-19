"""Compare R=13 with R=22 on repeated boundary crossings. No saved lookup tables."""
import layout as L
from random import Random
if not __debug__: raise RuntimeError('enable assertions')
rng=Random(2419)
tests=[]
for d in [4,6,9,17,50]:
    n=10**d
    for x,y in [(0,0),(n-1,0),(n-1,n-1),(n//2-1,n//2),
                (int('09'*(d//2)+'0'*(d%2)),int('90'*(d//2)+'9'*(d%2))),
                (int('8'*d),int('1'*d)),(rng.randrange(n),rng.randrange(n))]:
        tests.append((d,x,y))
for d,x,y in tests:
    L.R=22
    code=L.encode(d,x,y)
    L.R=13
    assert L.encode(d,x,y)==code
    assert L.decode(d,code)==(x,y)
    print(d, x, y, code)
print(len(tests),'forward comparisons and inverse checks passed')
