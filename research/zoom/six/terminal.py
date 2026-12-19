"""Exact degree bounds for conflicts in terminal 100-rank tiles."""
if not __debug__:raise RuntimeError("enable assertions")
def gray(x):
    return x^(x>>1)

for n in [40,76,100]:
    maximum=0
    for a in range(0,128,4):
        for x in range(a,a+n):
            count=sum((gray(x)^gray(y)).bit_count()>6 for y in range(a,a+n))
            maximum=max(maximum,count)
    print(n,maximum)
    assert maximum=={40:0,76:1,100:7}[n]
# Arbitrary common shifts by multiples of 64 preserve distances within a span <100.
for a in range(0,128):
    for b in range(a,a+100):
        assert (gray(a)^gray(b)).bit_count()==(gray(a+64)^gray(b+64)).bit_count()
print('common translations by 64 checked')
