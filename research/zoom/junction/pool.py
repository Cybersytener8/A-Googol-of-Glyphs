"""Output sorted supersets of the usable positive block differences."""
from itertools import combinations, product


def pool(d, k, cap):
    assert cap in (5, 7) and d > k
    B, H = 100**(d-k), 100**d
    # Remove the unit digit of a signed expansion. The remaining r terms
    # are within B of B*q, where q is the block rank gap. Low terms total
    # less than 2**cut, which is smaller than B.
    r = cap // 2
    cut = max(0, B.bit_length()-6)
    powers = [1 << i for i in range(cut, H.bit_length()+1)]
    gaps = {1}  # no retained term
    for j in range(1, r+1):
        pad = (1 << cut)-1 if j < r else 0
        for terms in combinations(powers, j):
            if any(y == x*2 for x, y in zip(terms, terms[1:])):
                continue
            for signs in product([1, -1], repeat=j-1):
                n = terms[-1]+sum(x*s for x, s in zip(terms, signs))
                # ceil((n-pad)/B) - 1 through floor((n+pad)/B) + 1
                lo = max(1, (n-pad-1)//B)
                hi = min(100**k-1, (n+pad)//B+1)
                gaps.update(range(lo, hi+1))
    return sorted(gaps)


if __name__ == '__main__':
    for d, k, cap in [(5, 4, 5), (9, 8, 7), (50, 8, 7)]:
        g = pool(d, k, cap)
        print(d, k, cap, len(g), *g, flush=True)
