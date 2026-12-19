
"""Local queries for the coloured hierarchical Gray layout. Python 3.10+."""
def period(w):
    return 1<<max(0,(672*w//1000).bit_length()-1)

def agree(a,b,p):
    u=(a-b+p//2)%p-p//2
    return max(0,-u),max(0,u)

def urgent(i,j,n):
    if i%10==0 and 0<i<n and j%10 in (1,9):return 0
    if j%10==0 and 0<j<n and i%10 in (1,9):return 1
    return 2+2*(j%2)+i%2

def bad(a,b,h):
    p=period(h)
    if abs(a-b)+h<=171*p:return False
    for u in range(a//p,(a+h-1)//p+1):
        for v in range(b//p,(b+h-1)//p+1):
            z=u^v
            if (z^(2*z)).bit_count()>8 and max(0,a-u*p,b-v*p)<min(p,a+h-u*p,b+h-v*p):return True
    return False

def distance(a,b):
    z=a^b
    return (z^(z>>1)).bit_count()

from functools import lru_cache

def risk(a,b,h):
    if a>b:a,b=b,a
    if h==100:
        # Rebase by a multiple of 512 periods. Quotients differ by < 157.
        k=a//32768*32768
        a-=k
        b-=k
    return exact_risk(a,b,h)

@lru_cache(maxsize=150000)
def exact_risk(a,b,h):
    if h==1:return distance(a,b)>6
    p=period(h)
    if abs(a-b)+h<=43*p:return False
    for u in range(a//p,(a+h-1)//p+1):
        for v in range(b//p,(b+h-1)//p+1):
            z=u^v
            if (z^(2*z)).bit_count()>6 and max(0,a-u*p,b-v*p)<min(p,a+h-u*p,b+h-v*p):return True
    return False

def chain(pool,ends,compatible):
    # Fix both endpoints. Fill in from the first endpoint.
    for u in pool:
        if not ends(u,0):continue
        for v in pool:
            if v==u or not ends(v,1):continue
            path=[u]
            for j in range(6):
                w=next((k for k in pool if k!=v and k not in path and compatible(path[-1],k) and
                        (j<5 or compatible(k,v))),None)
                if w is None:break
                path.append(w)
            if len(path)==7:return path+[v]
    return None

def copies(offsets,span,h):
    phases=sorted({(-v)%h for v in offsets})
    gap,t=max((b-a,a) for a,b in zip(phases,phases[1:]+[phases[0]+h]))
    return tuple((v+t)//h for v in offsets),1+(span-gap-t)//h

from itertools import product

R=13
INNER=[10*y+x for y in range(1,9) for x in range(1,9)]
NB={i:(i-1,i+1,i-10,i+10) for i in INNER}

def box(c,n,r):
    return range(max(0,c-r),min(n,c+r+1))

class Level:
    def __init__(self,n,w,starts,lines):
        self.n,self.w,self.starts,self.lines=n,w,starts,lines
        self.h=w//100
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
            if pos%10: color=9+2*axis+pos%2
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
            ev.extend([(e[0]+4,)+e[1:] for e in ev if e[0]>=9])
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
        if axis<0:
            chosen=[next(i for i in range(M) if free(i))]
        else:
            step=10 if axis==0 else 1
            corners=[tuple(i-step for i in positions[0]),tuple(i+step for i in positions[-1])]
            def ok(t,end):
                return all(not self.conflict(c,b+t,self.maps[c][k]) for c,b,k in zip(cells,first,corners[end]))
            def accepts(t,end):
                return all(not self.risk(c,b+t,self.maps[c][k]) for c,b,k in zip(cells,first,corners[end]))
            def compat(i,j):
                return all(not self.risk(c,b+i,b+j) for c,b in zip(cells,first))
            key=(axis,x,y)
            if self.h==1:
                if 9<=color<13:
                    save=[]
                    if M<=76:
                        for end in (0,1):
                            t=next(t for t in range(M) if free(t) and accepts(t,end))
                            reserve(t)
                            save.append(t)
                    self.saved[key]=save
                    self.done.add(e)
                    return
                pool=[t for t in range(M) if free(t)]
                if color>=13 and M<=76:
                    u,v=self.saved[key]
                    chosen=[u]
                    for k in range(6):
                        t=next(t for t in pool if t not in chosen and compat(chosen[-1],t) and (k<5 or compat(t,v)))
                        chosen.append(t)
                    chosen.append(v)
                else:
                    chosen=chain(pool,accepts,compat)
                assert chosen is not None
            else:
                wide=5*self.h<=13*period(self.h)
                limit=82 if wide else 78
                small=75 if wide else 73
                gap=min(100,171*period(self.h)//self.h)
                key=(axis,x,y)
                if 9<=color<13:
                    assert M>=66
                    save=[]
                    if M<=limit:
                        for i in range(2 if M<=small else 1):
                            t=next(j for j in range(max(0,M-gap),min(M,gap)) if free(j) and (M>small or ok(j,i)))
                            reserve(t)
                            save.append(t)
                    self.saved[key]=save
                    self.done.add(e)
                    return
                pool=[j for j in range(M) if free(j)]
                halves=[pool] if M<=gap else [[j for j in pool if j<M//2],[j for j in pool if j>=M//2]]
                big=max(halves,key=len)
                def ends(P):
                    u=next(j for j in P if ok(j,0))
                    v=next(j for j in P if j!=u and ok(j,1))
                    return [u]+[j for j in P if j not in (u,v)][:6]+[v]
                if color<=8:
                    chosen=pool[:8] if M<=56 else ends(big)
                elif M>limit:
                    chosen=ends(big)
                elif M<=small:
                    u,v=self.saved[key]
                    chosen=[u]+big[:6]+[v]
                else:
                    bridge,=self.saved[key]
                    if len(halves)==1:
                        halves=[pool[:len(pool)//2],pool[len(pool)//2:]]
                    chosen=None
                    for A,B in (halves,halves[::-1]):
                        left=next((j for j in A if ok(j,0)),None)
                        right=next((j for j in B if ok(j,1)),None)
                        if left is not None and right is not None:
                            P=[j for j in A if j!=left][:5]
                            Q=[j for j in B if j!=right][:5-len(P)]
                            chosen=[left]+P+[bridge]+Q+[right]
                            break
                    if chosen is None:
                        u=next(j for j in pool if ok(j,0))
                        A=next(A for A in halves if u in A)
                        v=next(j for j in A if j!=u and ok(j,1))
                        chosen=[u,bridge]+[j for j in A if j not in (u,v)][:5]+[v]
                assert len(chosen)==8 and ok(chosen[0],0) and ok(chosen[-1],1)
                pool=sorted(set(pool+chosen))
                alternative=chain(pool,accepts,compat)
                if alternative is not None:
                    if color>=13:
                        for t in self.saved[key]:
                            for c,b in zip(cells,first):self.slots[c].remove(b+t)
                    chosen=alternative
        for pos,t in zip(positions,chosen):
            for c,k,b in zip(cells,pos,first):
                self.maps[c][k]=b+t
                self.slots[c].add(b+t)
        self.done.add(e)

    def risk(self,c,i,j):
        a=self.starts[c]
        return risk(a+i*self.h,a+j*self.h,self.h)

    def conflict(self,c,i,j):
        a=self.starts[c]
        return bad(a+i*self.h,a+j*self.h,self.h)

    def tile(self,x,y):
        if self.n==1:return {i:i for i in range(100)}
        c=x,y
        for e in self.incident(x,y):self.apply(e)
        m=self.maps[c]
        if len(m)==100:return m
        F=lambda i,j:self.conflict(c,i,j)
        for start,step in [(0,1),(90,1),(0,10),(9,10)]:
            if start+step in m:continue
            pool=sorted(set(range(100))-set(m.values()))
            group=max([[j for j in pool if j//50==k] for k in (0,1)],key=len)
            u=next(j for j in group if not F(m[start],j))
            v=next(j for j in group if j!=u and not F(m[start+9*step],j))
            def ok(i,e):return not self.risk(c,i,m[start+9*step*e])
            alternative=chain(pool,ok,lambda i,j:not self.risk(c,i,j))
            if alternative is None:
                assert self.h>1
                alternative=[u]+[t for t in group if t not in (u,v)][:6]+[v]
            for i,j in enumerate(alternative,1):m[start+i*step]=j
        free=sorted(set(range(100))-set(m.values()))
        m.update(zip(INNER,free))
        for attempt in range(17):
            threshold=8 if attempt==16 else 6
            if 0<attempt<16:
                m.update(zip(INNER,[free[(i*(2*attempt+1)+13*attempt)%64] for i in range(64)]))
            failed=False
            F=(lambda i,j:self.risk(c,i,j)) if threshold==6 else (lambda i,j:self.conflict(c,i,j))
            for k in INNER:
                if all(not F(m[k],m[j]) for j in NB[k]):continue
                q=next((q for q in INNER if q!=k and q not in NB[k] and
                       all(not F(m[q],m[j]) for j in NB[k]) and all(not F(m[k],m[j]) for j in NB[q])),None)
                if q is None:
                    assert threshold==6 and self.h>1
                    # Try a rotation on three pairwise nonadjacent interior cells.
                    options=[u for u in INNER if u!=k and u not in NB[k]]
                    into=[u for u in options if all(not F(m[u],m[j]) for j in NB[k])]
                    out=[u for u in options if all(not F(m[k],m[j]) for j in NB[u])]
                    pair=next(((u,v) for u in into for v in out if u!=v and u not in NB[v] and
                               all(not F(m[v],m[j]) for j in NB[u])),None)
                    if pair:
                        u,v=pair
                        m[k],m[u],m[v]=m[u],m[v],m[k]
                    else:failed=True
                    continue
                m[k],m[q]=m[q],m[k]
            if not failed:break
        assert sorted(m.values())==list(range(100))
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

def encode(d,x,y):
    r=query(d,xy=(x,y))
    return r^(r>>1)^(100**d//2)

def decode(d,word):
    if not isinstance(d,int) or d<1 or not isinstance(word,int) or not 0<=word<100**d:raise ValueError('invalid word or depth')
    r=word^(100**d//2)
    shift=1
    while shift<r.bit_length():
        r^=r>>shift
        shift*=2
    return query(d,rank=r)
