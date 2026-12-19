from old import Level,period
from collections import Counter
def run(d):
 g={(0,0):0}
 for k in range(d):
    n=10**k;w=100**(d-k)
    def p(x):
        a=w
        while x%10==0:x//=10;a*=100
        return period(a)
    lines={i:p(i) for i in range(1,n)}
    L=Level(n,w,g,(lines,lines))
    g={(10*x+i%10,10*y+i//10):a+m*w//100 for (x,y),a in g.items() for i,m in L.tile(x,y).items()}
 stats=Counter()
 for (x,y),a in g.items():
    for dx,dy in [(1,0),(0,1)]:
        if x<dx or y<dy:continue
        b=g[x-dx,y-dy]
        z=a^b
        c=(z^(z>>1)).bit_count()
        if c>6:stats[(c,'seam' if (x if dx else y)%10==0 else 'internal')]+=1
 print(d,stats)
for d in [2,3]:run(d)
