"""Second lower-bound implementation. Only the Python standard library is used.
No witness data, C++ output or hard-coded surviving schedules are read.
"""
from functools import cache
from itertools import combinations, product

if not __debug__: raise RuntimeError('do not use -O')

def split(a=1,b=1,covered=1):
    # The i-th bit of each integer indicates the presence of digit i.
    if covered == (1<<100)-1:
        yield tuple(tuple(i for i in range(100) if m>>i&1) for m in (a,b))
        return
    n=(covered^(covered+1)).bit_length()-1  # first zero bit
    if a.bit_count()<10 and (b<<n).bit_length()<=100 and not (covered & (b<<n)):
        yield from split(a | 1<<n,b,covered | (b<<n))
    if b.bit_count()<10 and (a<<n).bit_length()<=100 and not (covered & (a<<n)):
        yield from split(a,b | 1<<n,covered | (a<<n))

def pool(c,d):
    # Enumerate distinct positive exponents, even adjacent ones. Largest sign is +.
    H=100**d
    yield 1
    for k in range(1,c//2+1):
        for pos in combinations(range(1,(2*H-1).bit_length()),k):
            for signs in product((-1,1),repeat=k-1):
                g=(1<<pos[-1])+sum(a<<i for a,i in zip(signs,pos))
                for z in (-1,0,1) if 2*k<c else (0,):
                    if 0<g+z<H:yield g+z

@cache
def differences(D):
    return frozenset(v-w for v in D for w in D)

def strip(S,D):
    r=differences(D)
    for x in S:
        q,m=divmod(x,100)
        if q and m in r:yield q
        if m-100 in r:yield q+1

@cache
def path_ok(L,steps):
    near=tuple(tuple(i for i,x in enumerate(L) if abs(x-y) in steps) for y in L)
    if any(not row for row in near):return False
    if sum(len(row)==1 for row in near)>2:return False
    # Try the most constrained start first. This does not restrict the search.
    @cache
    def visit(v,unused):
        return not unused or any(visit(i,unused^(1<<i)) for i in near[v] if unused>>i&1)
    found=any(visit(i,1023^(1<<i)) for i in sorted(range(10),key=lambda v:len(near[v])))
    visit.cache_clear()
    return found

def feasible(D,S):
    return path_ok(D,differences(D).intersection(S))

def endpoint_fail(A,base,verbose=False):
    E={(0,0)}
    S=base
    for j,L in enumerate(A):
        links={}
        for h in {y-x for x in L for y in L if x!=y}:
            for v,w in E:
                if any(abs((100 if j else 1)*h+v-u) in S for _,u in E):
                    links.setdefault((h,None),set()).add(v)
                for e,u in E:
                    if abs((100 if j else 1)*h+v-u) in S:
                        links.setdefault((h,e),set()).add(v)
        @cache
        def ends_at(x,entry,t):
            if not t:return {x}
            result=set()
            for y in t:
                for v in links.get((y-x,entry),()):
                    result.update(ends_at(y,v,t-{y}))
                    if len(result)==len(t):return result
            return result
        E={(x,y) for x in L for y in ends_at(x,None,frozenset(L)-{x})}
        ends_at.cache_clear()
        if verbose:print(j+1,L,len(E),sorted({h for h,v in links if v==None}),sorted({abs(u-v) for u,v in E}))
        if not E:return j+1
        if j:S=set(strip(S,A[j-1]))
    return 0

def test(cap,depth):
    gaps=set(pool(cap,depth))
    counts=[0]*depth
    last=[]
    def walk(ids,U,V):
        j=len(ids)
        for i,(X,Y) in enumerate(pairs):
            if not j and X>Y:continue
            if not feasible(X,U) or not feasible(Y,V):continue
            counts[j]+=1
            if j+1<depth:
                walk(ids+(i,),set(strip(U,X)),set(strip(V,Y)))
            else:
                last.append(ids+(i,))
    walk((),gaps,gaps)
    print('cap',cap,'depth',depth,'gap count',len(gaps),'prefixes',counts,flush=True)
    for seq in last:
        failed=[endpoint_fail(axis,gaps) for axis in zip(*(pairs[i] for i in seq))]
        print(' ',seq,'first failures',failed,flush=True)
        assert any(failed), (seq,failed)

if __name__=='__main__':
    pairs=sorted(split())
    assert len(pairs)==14
    for i,(x,y) in enumerate(pairs):
        assert sorted(a+b for a in x for b in y)==list(range(100))
        print(i,x,y)
    for c,d in [(2,1),(3,2),(4,4),(5,5),(7,8)]:
        test(c,d)
    print('All required caps excluded.')
