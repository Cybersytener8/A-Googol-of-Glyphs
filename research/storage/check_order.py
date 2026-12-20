"""Check all possible combinations of leaf rules and every adjacent pair of domains."""
from collections import Counter
from random import Random
from order import capacity, grid, scheme, count, INTERIOR, BAD, encode, decode, permute, recover

if not __debug__:
    raise RuntimeError("enable assertions")


def leaves(root):
    states = Counter({root:1})
    for _ in range(6):
        new = Counter()
        for rule,m in states.items():
            for _,child in grid.rules[rule]:
                new[child] += m
        states = new
    assert sum(states.values()) == 10**6
    out = Counter()
    for rule,m in states.items():
        assert all(child==-1 for _,child in grid.rules[rule])
        out[tuple(d for d,_ in grid.rules[rule])] += m
    return out


def verify(a):
    assert sorted(a)==list(range(100))
    groups = scheme(a)
    assert sorted(i for g in groups for i in g)==list(INTERIOR)
    domains = [{u} for u in a]
    for g in groups:
        choices = {a[i] for i in g}
        for i in g:
            domains[i] = choices
    for i in range(100):
        for j in (i+1,i+10):
            if j>=100 or (j==i+1 and j%10==0):
                continue
            assert all(abs(v-u) not in BAD for u in domains[i] for v in domains[j])
    M = count(groups)
    assert M >= 2**80
    for n in (0, 2**80-1, M-1, rng.randrange(M)):
        b = permute(a,n)
        assert sorted(b)==list(range(100)) and all(v in domains[i] for i,v in enumerate(b))
        assert recover(a,b)==n
    return M


rng = Random(710)
# For gaps below 100, low 8 bits cover every case. If a carry reaches
# bit 8, binary XOR extends its top run, leaving the Gray cost unchanged.
def gray(n):
    return n^(n>>1)


assert BAD == {g for g in range(1,100)
              if any((gray(t)^gray(t+g)).bit_count()>6 for t in range(256))}
X,Y = map(leaves,grid.roots)
print('Leaf types',len(X),len(Y),'pairs',len(X)*len(Y))
hist = Counter()
minimum = 64**64
for x,n in X.items():
    for y,m in Y.items():
        M = verify(tuple(u+v for v in y for u in x))
        minimum = min(minimum,M)
        hist[M.bit_length()-1] += n*m
assert sum(hist.values())==10**12
print('Smallest permutation count',minimum)
print('Minimum and maximum whole bits per tile',min(hist),max(hist))
print('Total whole bits using local capacities',sum(bits*n for bits,n in hist.items()))
print('Total whole bytes using local capacities',sum((bits//8)*n for bits,n in hist.items()))
for x,y in [(0,0),(999999,999999)]+[(rng.randrange(10**6),rng.randrange(10**6)) for _ in range(100)]:
    data = rng.randbytes(10)
    t = rng.getrandbits(333)
    words = encode(x,y,data,t)
    assert decode(x,y,words,t)==data
    assert sorted(words)==sorted(grid.encode(10*x+i%10,10*y+i//10,t) for i in range(100))
    for i in range(100):
        if i not in INTERIOR:
            assert words[i]==grid.encode(10*x+i%10,10*y+i//10,t)
    other = rng.randbytes(capacity(x,y))
    encoded = encode(x,y,other,t,variable=True)
    assert decode(x,y,encoded,t,variable=True)==other
print('102 fixed and 102 variable Gray round trips passed')
