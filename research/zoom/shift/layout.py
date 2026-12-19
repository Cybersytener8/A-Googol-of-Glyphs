"""One hierarchical rank permutation valid for all nonnegative translations."""
from functools import lru_cache
from itertools import product


def signed_weight(n):
    if n < 0:
        raise ValueError("negative input")
    count = 0
    while n:
        if n & 1:
            n -= 2 - (n % 4)
            count += 1
        n //= 2
    return count


def worst(gap):
    return 2*signed_weight(gap) - (gap & 1)


@lru_cache(maxsize=8)
def forbidden(h):
    if h == 1:
        return frozenset()
    p = period(h)
    gaps = (171, 173, 179, 181, 203, 205, 211, 213)
    return frozenset(i for i in range(1, 100) if any(abs(i*h-k*p) < h for k in gaps))


def path(pool, u, v, M, F, bridge):
    """Connect two distinct prescribed ends with six intermediate copies."""
    assert u != v and u in pool and v in pool
    rest = [j for j in pool if j not in (u, v, bridge)]
    def left(j):
        return j < M//2
    A = [j for j in rest if left(j) == left(u)]
    B = [j for j in rest if left(j) != left(u)]
    if bridge is None and M <= min(F, default=100):
        assert not F or M <= min(F)
        return [u] + rest[:6] + [v]
    if bridge is not None:
        if left(u) != left(v):
            take = min(5, len(A))
            return [u] + A[:take] + [bridge] + B[:5-take] + [v]
        if len(A) >= 5:
            return [u] + A[:5] + [bridge, v]
        w = next(j for j in B if abs(v-j) not in F)
        return [u, bridge] + [j for j in B if j != w][:4] + [w, v]
    assert len(pool) >= 25
    if left(u) == left(v):
        if len(A) >= 6:
            return [u] + A[:6] + [v]
        a = next(j for j in B if abs(u-j) not in F)
        b = next(j for j in B if j != a and abs(v-j) not in F)
        return [u,a] + [j for j in B if j not in (a,b)][:4] + [b,v]
    for a, b, group, reverse in ((u,v,B,False), (v,u,A,True)):
        if len(group) >= 6:
            w = next((j for j in group if abs(a-j) not in F), None)
            if w is not None:
                seq = [a,w] + [j for j in group if j != w][:5] + [b]
                return seq[::-1] if reverse else seq
    a,b = next((a,b) for a in A for b in B if abs(a-b) not in F)
    return [u] + [j for j in A if j != a][:4] + [a,b,v]


def complete(m, F):
    """Fill the interior of a square with any fixed perimeter."""
    free = sorted(set(range(100))-set(m.values()))
    assert len(free) == 64
    if not F:
        m.update(zip(INNER,free))
        return
    core = [i for i in INNER if 2 <= i//10 <= 7 and 2 <= i%10 <= 7
            and not (i//10 in (4,5) and i%10 in (4,5))]
    other = [i for i in INNER if i not in core]
    first, last = free[:32], free[32:]
    if first[-1]-first[0] <= last[-1]-last[0]:
        first,last = last,first
    m.update(zip(core, first))
    options = {i:[t for t in last if all(abs(t-m[j]) not in F
                     for j in NB[i] if j in m)] for i in other}
    owner = {}
    def augment(i, seen):
        for t in options[i]:
            if t not in owner:
                owner[t] = i
                return True
        for t in options[i]:
            if t not in seen:
                seen.add(t)
                if augment(owner[t],seen):
                    owner[t] = i
                    return True
        return False
    for i in sorted(other, key=lambda i:len(options[i])):
        if not augment(i,set()):
            raise AssertionError("no matching")
    m.update((i,t) for t,i in owner.items())


def period(w):
    return 1<<max(0,(67*w//100).bit_length()-1)

def agree(a,b,p):
    u=(a-b+p//2)%p-p//2
    return max(0,-u),max(0,u)

def urgent(i,j,n):
    if i%10==0 and 0<i<n and j%10 in (1,9):return 0
    if j%10==0 and 0<j<n and i%10 in (1,9):return 1
    return 2+2*(j%2)+i%2

def copies(offsets,span,h):
    phases=sorted({(-v)%h for v in offsets})
    gap,t=max((b-a,a) for a,b in zip(phases,phases[1:]+[phases[0]+h]))
    return tuple((v+t)//h for v in offsets),1+(span-gap-t)//h



R=28
INNER=[10*y+x for y in range(1,9) for x in range(1,9)]
NB={i:(i-1,i+1,i-10,i+10) for i in INNER}

def box(c,n,r):
    return range(max(0,c-r),min(n,c+r+1))

class Level:
    def __init__(self,n,w,starts,lines):
        self.n,self.w,self.starts,self.lines=n,w,starts,lines
        self.h=w//100
        self.F=forbidden(self.h)
        self.done=set()
        self.slots={}
        self.maps={}
        self.events={}
        self.sides={}
        self.saved={}

    def side(self,x,y,axis):
        key=(x,y,axis)
        if key not in self.sides:
            pos=(x,y)[axis]+1
            dx,dy=1-axis,axis
            a,b=agree(self.starts[x,y],self.starts[x+dx,y+dy],self.lines[axis][pos])
            span=self.w-max(a,b)
            assert 4*span>=self.w
            if pos%10:
                # Give the two sides at each parent corner first access to bridges.
                transverse = (y,x)[axis]
                priority = pos%10 in (1,9) and transverse%10 in (0,9)
                color = 9+axis if priority else 11+2*axis+pos%2
            else: color=6 if 3*span<self.w else 7+axis
            self.sides[key]=(color,axis,x,y,a,b)
        return self.sides[key]

    def incident(self,x,y):
        if (x,y) not in self.events:
            ev=[(urgent(i,j,self.n),-1,i,j) for i in (x,x+1) for j in (y,y+1)]
            if x: ev.append(self.side(x-1,y,0))
            if y: ev.append(self.side(x,y-1,1))
            if x+1<self.n: ev.append(self.side(x,y,0))
            if y+1<self.n: ev.append(self.side(x,y,1))
            for e in list(ev):
                if e[0] >= 9:
                    c = 15+2*e[1]+((e[2+e[1]]+1)%2)
                    ev.extend([(c,)+e[1:], (c+4,)+e[1:]])
            assert len(set(e[0] for e in ev))==len(ev)
            self.events[x,y]=sorted(ev)
        return self.events[x,y]

    def corner(self,i,j):
        L=(4 if urgent(i,j,self.n)<2 else 14)*self.h
        xs=range(max(0,i-1),min(self.n,i+1))
        ys=range(max(0,j-1),min(self.n,j+1))
        px=self.lines[0][i] if len(xs)==2 else 1
        py=self.lines[1][j] if len(ys)==2 else 1
        groups=([[(x,y) for x in xs] for y in ys] if px>=py else
                [[(x,y) for y in ys] for x in xs])
        s={}
        for g in groups:
            s[g[0]]=0
            if len(g)==2:
                a,b=agree(self.starts[g[0]],self.starts[g[1]],max(px,py))
                s[g[1]]=b-a
        if len(groups)==2:
            g,f=groups
            lo=max(map(s.get,g))-min(map(s.get,f))-(self.w-L)
            hi=(self.w-L)+min(map(s.get,g))-max(map(s.get,f))
            delta=lo+(self.starts[g[0]]-self.starts[f[0]]-lo)%min(px,py)
            assert delta<=hi
            delta+=min((hi-delta)//min(px,py),max(0,(min(px,py)//2-delta)//min(px,py)))*min(px,py)
            assert delta<=hi
            for c in f:s[c]+=delta
        low=min(s.values())
        return list(s),[v-low for v in s.values()],[[9*(x<i)+90*(y<j) for x,y in s]],L

    def apply(self,e):
        if e in self.done:return
        color,axis,x,y=e[:4]
        if axis<0:
            cells,offsets,positions,span=self.corner(x,y)
        else:
            cells=[(x,y),(x+1-axis,y+axis)]
            offsets=e[4:]
            span=self.w-max(offsets)
            positions=[(9+10*k,10*k) if axis==0 else (90+k,k) for k in range(1,9)]

        for c in cells:
            if color:
                for prev in self.incident(*c):
                    if prev[0]>=color:break
                    self.apply(prev)
            self.slots.setdefault(c,set())
            self.maps.setdefault(c,{})
        first,M=copies(offsets,span,self.h)
        def free(t):
            return all(b+t not in self.slots[c] for b,c in zip(first,cells))
        def reserve(t):
            assert free(t)
            for b,c in zip(first,cells):self.slots[c].add(b+t)

        if axis < 0:
            chosen = [next(i for i in range(M) if free(i))]
        else:
            key = (axis,x,y)
            F = self.F
            step = 10 if axis == 0 else 1
            def accepts(t, end):
                pos = positions[-1] if end else positions[0]
                off = step if end else -step
                return all(abs(b+t-self.maps[c][k+off]) not in F
                           for b,c,k in zip(first,cells,pos))
            if 9 <= color < 15:
                self.saved[key] = []
                if 73 <= M <= 80:
                    G = min(F, default=100)
                    t = next(j for j in range(max(0,M-G),min(M,G)) if free(j))
                    reserve(t)
                    self.saved[key].append(t)
                self.done.add(e)
                return
            if 15 <= color < 19:
                if M <= 81:
                    for end in (0,1):
                        t = next(j for j in range(M) if free(j) and accepts(j,end))
                        reserve(t)
                        self.saved[key].append(t)
                self.done.add(e)
                return
            saved = self.saved.get(key, [])
            pool = [j for j in range(M) if free(j)] + saved
            if saved:
                u,v = saved[-2:]
            else:
                u = next(j for j in pool if accepts(j,0))
                v = next(j for j in pool if j != u and accepts(j,1))
            chosen = path(pool,u,v,M,F,saved[0] if len(saved)==3 else None)
            assert len(set(chosen)) == len(chosen) == 8
            assert all(abs(i-j) not in F for i,j in zip(chosen,chosen[1:]))
        for pos,t in zip(positions,chosen):
            for c,k,b in zip(cells,pos,first):
                self.maps[c][k] = b+t
                self.slots[c].add(b+t)
        self.done.add(e)

    def tile(self,x,y):
        if self.n == 1:
            return {i:i for i in range(100)}
        c = x,y
        for e in self.incident(x,y):
            self.apply(e)
        m = self.maps[c]
        if len(m)==100:
            return m
        for start,step in [(0,1),(90,1),(0,10),(9,10)]:
            if start+step in m:
                continue
            pool = sorted(set(range(100))-set(m.values()))
            group = max(([j for j in pool if j//50 == k] for k in (0,1)),key=len)
            u = next(j for j in group if abs(m[start]-j) not in self.F)
            v = next(j for j in group if j!=u and abs(m[start+9*step]-j) not in self.F)
            for i,j in enumerate([u]+[t for t in group if t not in (u,v)][:6]+[v],1):
                m[start+i*step] = j
        complete(m, self.F)
        assert sorted(m.values())==list(range(100))
        assert all(abs(m[k]-m[k-step]) not in self.F for k in range(100)
                   for step in (1,10) if k>=step and (step==10 or k%10))
        return m

    def descend(self,x,y):
        n=10*self.n
        ranges=[box(c,n,R) for c in (x,y)]
        lines=[{i:period(self.h) if i%10 else self.lines[a][i//10]
                for i in range(r.start+1,r.stop)} for a,r in enumerate(ranges)]
        starts={}
        tiles={}
        for u,v in product(*ranges):
            c=u//10,v//10
            if c not in tiles:tiles[c]=self.tile(*c)
            starts[u,v]=self.starts[c]+self.h*tiles[c][u%10+10*(v%10)]
        return Level(n,self.h,starts,lines)

def query(d,*,xy=None,rank=None):
    if not isinstance(d,int) or d<1 or (xy is None)==(rank is None):raise ValueError('supply d>=1 and either xy or rank')
    n=10**d
    if xy is not None:
        if len(xy)!=2 or not all(isinstance(v,int) and 0<=v<n for v in xy):raise ValueError('invalid coordinates')
    elif not isinstance(rank,int) or not 0<=rank<n*n:raise ValueError('invalid rank')
    level=Level(1,n*n,{(0,0):0},({},{}))
    x=y=0
    for step in range(d):
        m=level.tile(x,y)
        n//=10
        if xy is not None:
            k=xy[0]//n%10+10*(xy[1]//n%10)
        else:
            slot=(rank-level.starts[x,y])//level.h
            k=next(i for i in m if m[i]==slot)
        start=level.starts[x,y]+m[k]*level.h
        x,y=10*x+k%10,10*y+k//10
        if n>1:level=level.descend(x,y)
    return start if xy is not None else (x,y)


def encode(d,x,y,offset=0):
    if not isinstance(offset,int) or offset<0:
        raise ValueError('invalid offset')
    r=query(d,xy=(x,y))+offset
    return r^(r>>1)


def decode(d,word,offset=0):
    if not isinstance(offset,int) or offset<0 or not isinstance(word,int) or word<0:
        raise ValueError('invalid argument')
    r=word
    shift=1
    while shift<r.bit_length():
        r^=r>>shift
        shift*=2
    return query(d,rank=r-offset)
