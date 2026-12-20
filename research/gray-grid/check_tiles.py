"""Check every domain pair, without running the heuristic generator."""
from tiles import (read_certificates,cells,arrangements,rank,unrank,capacity,encode,decode)
from collections import Counter
from random import Random
if not __debug__:raise RuntimeError('enable assertions')

def gray(i):
    return i^(i>>1)

# Low eight bits suffice. The proof in the note also gives the exact cost.
bad={g for g in range(1,100)
     if max((gray(i)^gray(i+g)).bit_count() for i in range(256))>6}
print('Forbidden gaps',sorted(bad))
pairs=[(i,j) for i in range(100) for j in (i+1,i+10)
       if j<100 and (j==i+10 or j%10)]
assert len(pairs)==180
rng=Random(517)
hist=Counter()
seen=set()
minM=None
for a,n,ref,groups in read_certificates():
    assert a not in seen
    seen.add(a)
    assert sorted(a)==sorted(ref)==list(range(100))
    assert all(ref[i]==a[i] for i in range(100) if i not in cells)
    assert sorted(i for g in groups for i in g)==list(cells)
    domain=[{v} for v in ref]
    for g in groups:
        d={ref[i] for i in g}
        for i in g:domain[i]=d
    for i,j in pairs:
        assert all(abs(u-v) not in bad for u in domain[i] for v in domain[j])
    M=arrangements(groups)
    if minM is None or M<minM:
        minM=M
        sizes=sorted(map(len,groups),reverse=True)
        first=len(seen)
    b=M.bit_length()-1
    hist[b]+=n
    for z in [0,2**b-1,M-1,rng.randrange(M)]:
        out=unrank(ref,groups,z)
        assert sorted(out)==list(range(100))
        assert all(out[i] in domain[i] for i in range(100))
        assert rank(ref,groups,out)==z
assert len(seen)==3510 and sum(hist.values())==10**12
print('Types',len(seen),'internal edge tests',180*len(seen))
print('Minimum product',minM,'on line',first,'group sizes',sizes)
print('Min and max bits',min(hist),max(hist))
print('Total whole bits',sum(b*n for b,n in hist.items()))
print('Total whole bytes',sum((b//8)*n for b,n in hist.items()))
print('Bytes per tile, multiplicity',sorted(Counter({k:sum(n for b,n in hist.items() if b//8==k) for k in {b//8 for b in hist}}).items()))
for x,y in [(0,0),(999999,999999)]+[(rng.randrange(10**6),rng.randrange(10**6)) for _ in range(100)]:
    msg=rng.randbytes(capacity(x,y))
    for t in (0,rng.getrandbits(333)):
        words=encode(x,y,msg,t)
        assert decode(x,y,words,t)==msg
        assert max((words[i]^words[j]).bit_count() for i,j in pairs)<=6
print('All local domains verified. 14040 integer and 204 Gray round trips passed.')
