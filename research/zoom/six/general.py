"""General-depth hybrid, using the previous construction down to area 100."""
from old import Level
from compact import Compact
from layout import Level as Terminal

def query(d,*,xy=None,rank=None):
    if not isinstance(d,int) or d<1 or (xy is None)==(rank is None):raise ValueError('supply d>=1 and either xy or rank')
    n=10**d
    if xy is not None:
        if len(xy)!=2 or not all(isinstance(v,int) and 0<=v<n for v in xy):raise ValueError('invalid coordinates')
    elif not isinstance(rank,int) or not 0<=rank<n*n:raise ValueError('invalid rank')
    level=Level(1,n*n,{(0,0):0},({},{}))
    x=y=0
    for step in range(d):
        if level.w==10000:
            level=Compact(level.n,level.w,level.starts,level.lines)
        if level.w==100:
            level=Terminal(level.n,level.w,level.starts,level.lines)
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
