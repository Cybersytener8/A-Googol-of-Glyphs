"""Independent arithmetic audit. No use of the layout routines."""
from fractions import Fraction as F
from itertools import product
if not __debug__:raise RuntimeError("enable assertions")
def gray(x):
    return x^(x>>1)
def direct(h):
    p=1
    while 200*p<=67*h:p*=2
    return p

# Parent 9 in the 100 children of a depth-seven grid.
h=10**10
p=direct(h)
start=919*h
stop=start+h
print("h, p, source", h,p,start)
witnesses={}
for j in range(100):
    if j==19:continue
    offset=(900+j)*h
    # Possible integer shifts in units of p. The cost is constant until
    # the source crosses a quotient boundary, since the remainder is shared.
    for k in range((offset-stop)//p, (offset+h-start)//p+1):
        x=max(start,offset-k*p)
        end=min(stop,offset+h-k*p)
        while x<end:
            y=x+k*p
            cost=(gray(x)^gray(y)).bit_count()
            if cost>8:
                assert cost==10 and x%p==y%p and offset<=y<offset+h
                witnesses.setdefault(j,(x,y,cost))
            x=(x//p+1)*p
for j,t in witnesses.items():print('partner',j,*t)
assert set(witnesses)==set(range(92,97))

# Check the direct image formula on quotient pairs with many carry lengths.
count=hits=0
for high in [0,1,3,7,15,255,2**35-1,2**100-1,2**297-1]:
    for u,d in product(range(256*high,256*high+256),range(1,299)):
        v=u+d
        count+=1
        if (gray(2*u)^gray(2*v)).bit_count()>8:
            assert v==(u^85)+256
            hits+=1
print('tested quotient pairs',count,'forbidden',hits)

# Safety margins for reservation order. Use lower bounds on the true G
# from the applicable case and from the side's own displacement.
for wide,small,medium,minimum in [(True,75,82,65),(False,73,78,57)]:
    for M in range(66,101):
        t0=max(F(335,1000),F(199-2*M,100))
        G=min(100,max(minimum,int(171*t0/F(128,100))))
        central=min(M,2*G-M)
        if M<=small:
            assert central>38+1+10
            assert M-58>=6 and (G>=M or (M-58+1)//2>=6)
        elif M<=medium:
            assert central>35 and M-57-10>=7
            if wide:assert central>38
            else:assert min(M,140-M)>38
        else:assert (M-56+1)//2>=12
for M in range(24,101):
    blocked=8 if M<32 else 24
    assert M-blocked>=8
    assert M<=56 or (M-blocked+1)//2>=12
print('allocation inequalities passed')
