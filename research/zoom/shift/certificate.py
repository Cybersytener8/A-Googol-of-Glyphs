"""Finite part of the proof. No layout import. Exact integer/rational arithmetic."""
from fractions import Fraction as Q
from itertools import combinations
if not __debug__:
    raise RuntimeError("enable assertions")


def digits(n):
    if n == 0:
        return 0
    if n % 2 == 0:
        return digits(n//2)
    # The even neighbour whose half is even gives nonadjacent digits.
    return 1 + digits((n-1 if n%4 == 1 else n+1)//2)


heavy = [k for k in range(1,299) if digits(k)>4]
assert heavy == [171,173,179,181,203,205,211,213]
print("heavy gaps", heavy)
# At a breakpoint an open inequality can only disappear. Check all open
# cells. The endpoint masks are subsets, so every permitted completion
# for the appropriate adjacent open cell also works at the endpoint.
lo, hi = Q(100,67), Q(200,67)
cuts = sorted({lo,hi} | {Q(k,j) for k in heavy for j in range(1,101)
                         if lo < Q(k,j) < hi})
families = set()
for a,b in zip(cuts,cuts[1:]):
    s = (a+b)/2
    F = tuple(j for j in range(1,100) if any((j-1)*s < k < (j+1)*s for k in heavy))
    families.add(F)
assert len(families)==272
print("open cells",len(cuts)-1,"distinct masks",len(families))
assert max(map(len,families))==12
assert min(f[0] for f in families if f)==57
assert max(f[-1]-f[0] for f in families if f)==21
print("degree <= 12, minimum gap 57, diameter <= 21")

# Include all pairs of blockers. The two labels can be at opposite extremes.
bound = [0]*15
for F in families:
    blocks = [sum(1 << y for j in F for y in (x-j,x+j) if 0 <= y < 100)
              for x in range(100)]
    for left,right in combinations(blocks,2):
        U = left | right
        size = U.bit_count()
        if size < 19:
            continue
        vals = sorted(((m & U).bit_count() for m in blocks), reverse=True)
        # At most four core corner labels occur twice.
        weights = sorted(vals+vals[:4], reverse=True)
        for k in range(9,15):
            if size >= 33-k:
                bound[k]=max(bound[k],sum(weights[:2*k]))
print("k, maximum overlap bound, required incidence count")
for k in range(9,15):
    print(k,bound[k],k*(33-k))
    assert bound[k] < k*(33-k)
assert bound[9:] == [200,215,228,240,252,264]
