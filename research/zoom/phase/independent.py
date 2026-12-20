"""Second implementation for k=5. No imports from the interval verifier."""
from functools import lru_cache
from itertools import combinations, product, permutations

if not __debug__:
    raise RuntimeError('enable assertions')


def gaps():
    # No mantissa approximation. Enumerate every signed sum with at most
    # three distinct powers, allowing adjacent powers too.
    B = 10**10
    out = {1}
    for j in range(1, 4):
        for terms in combinations([2**e for e in range(1, 81)], j):
            for signs in product((1,-1), repeat=j-1):
                g = terms[-1]+sum(x*y for x,y in zip(signs,terms))
                a, b = divmod(g,B)
                out.update((a, a+1))
                if not b:
                    out.add(a-1)
    return {n for n in out if 0 < n < 10**14}


def pairs():
    # Represent the set of occupied sums as bits of one integer.
    found = set()
    def fill(X,Y,mask):
        if mask == (1<<100)-1:
            found.add((X,Y))
            return
        d = (mask ^ (mask+1)).bit_length()-1
        for left in (True, False):
            A, B = (X,Y) if left else (Y,X)
            if len(A)==10 or d+B[-1]>=100:
                continue
            additions = sum(1<<(d+b) for b in B)
            if not mask & additions:
                a = A+(d,)
                fill(a if left else X, Y if left else a, mask | additions)
    fill((0,), (0,), 1)
    # Cross-check with digit partitions of the prime radices.
    mixed = set()
    for order in set(permutations((2,2,5,5))):
        a, b, c, d = order
        w = (1, a, a*b, a*b*c)
        for i,j in combinations(range(4),2):
            if order[i]*order[j] != 10:
                continue
            def digits(x,y):
                return tuple(sorted(u*w[x]+v*w[y] for u in range(order[x])
                                    for v in range(order[y])))
            mixed.add((digits(i,j),digits(*sorted(set(range(4))-{i,j}))))
    assert found == mixed and len(found) == 14
    return sorted(found)


@lru_cache(None)
def shifts(A):
    D = {u-v for u in A for v in A}
    return tuple(tuple(x for x in D if x%100==i) for i in range(100))


def strip(S,A):
    delta = shifts(A)
    return {(n-x)//100 for n in S for x in delta[n%100] if n>x}


@lru_cache(None)
def possible(A,small):
    adj = {x: frozenset(y for y in A if abs(x-y) in small) for x in A}
    if any(not a for a in adj.values()):
        return False
    @lru_cache(None)
    def reach(x, unused):
        return not unused or any(reach(y,unused-{y}) for y in adj[x] & unused)
    return any(reach(x,frozenset(A)-{x}) for x in A)


def failure(seq, S):
    # Traverse from a given incoming digit, remembering the set of possible
    # final blocks, in reverse recursion order compared with the C++ test.
    ends = {0:{0}}
    prev = (0,)
    for j,A in enumerate(seq):
        links = {}
        for delta in {a-b for a in A for b in A if a!=b}:
            d = 100*delta if j else delta
            choices = {u:{v for v in ends if abs(d+v-u) in S} for u in prev}
            for key in [None,*ends]:
                exits = ends[key] if key is not None else prev
                links[delta,key] = set().union(*(choices[x] for x in exits))
        @lru_cache(None)
        def last(a,entry,todo):
            if not todo:
                return {a}
            result = set()
            for b in todo:
                for v in links[b-a,entry]:
                    result.update(last(b,v,todo-{b}))
                    if result==todo:
                        return result
            return result
        ends = {a:R for a in A if (R:=last(a,None,frozenset(A)-{a}))}
        last.cache_clear()
        if not ends:
            return j+1
        if j:
            S = strip(S,prev)
        prev = A
    return 0


def check():
    factors = pairs()
    test = gaps()
    totals = [0]*7
    survivors = []
    def walk(prefix, X, Y):
        a = frozenset(i for i in X if i<100)
        b = frozenset(i for i in Y if i<100)
        for j,(u,v) in enumerate(factors):
            if not prefix and u>v:
                continue
            if possible(u,a) and possible(v,b):
                totals[len(prefix)] += 1
                if len(prefix)==6:
                    survivors.append(prefix+[j])
                else:
                    walk(prefix+[j], strip(X,u), strip(Y,v))
    walk([],test,test)
    print('k=5 direct pool',len(test),'path counts',totals,flush=True)
    for schedule in survivors:
        x,y = zip(*(factors[i] for i in schedule))
        a,b = failure(x,test),failure(y,test)
        print(schedule,a,b,flush=True)
        assert a or b
    print('No schedule survives.')


if __name__ == '__main__':
    check()
