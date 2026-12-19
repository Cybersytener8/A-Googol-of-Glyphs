"""Build consecutive tiles through three levels. Write scaled start ranks."""
from layout import Level,period
from array import array
import sys
if not __debug__:raise RuntimeError("enable assertions")
def build(d):
    g={(0,0):0}
    for k in range(min(3,d-1)):
        n=10**k
        w=100**(d-k)
        def line(i):
            z=w
            while i%10==0:z*=100;i//=10
            return period(z)
        lines={i:line(i) for i in range(1,n)}
        level=Level(n,w,g,(lines,lines))
        h=w//100
        g={(10*x+i%10,10*y+i//10):a+m*h for (x,y),a in g.items() for i,m in level.tile(x,y).items()}
    n=10**min(3,d-1)
    a=array('I',(g[x,y]//h for y in range(n) for x in range(n)))
    assert a.itemsize==4
    if sys.byteorder!='little':a.byteswap()
    with open(f'd{d}.bin','wb') as stream:a.tofile(stream)
    print('depth',d,'blocks per side',n)
if __name__=='__main__':
 for d in (3,4,5):build(d)
