"""Superset of the block gaps for the whole interval, with exact integer bounds."""
from itertools import combinations, product

B0 = 10**10
Q = 10**14
DEN = 10**16
CUT = 1 << 28


def interval_pool():
    # After scaling, B lies in B0*(1 +/- 1/DEN). The leading term
    # of a positive signed expansion is below twice the unscaled grid area.
    powers = [1 << i for i in range(28, 81)]
    gaps = {1}
    for j in (1, 2, 3):
        pad = CUT if j < 3 else 0
        for terms in combinations(powers, j):
            if any(b == 2*a for a, b in zip(terms, terms[1:])):
                continue
            for signs in product((-1, 1), repeat=j-1):
                s = terms[-1]+sum(t*x for t, x in zip(terms, signs))
                # (q-1)*B <= s+pad, (q+1)*B >= s-pad.
                lo = ((s-pad)*DEN-1)//(B0*(DEN+1))
                hi = (s+pad)*DEN//(B0*(DEN-1))+1
                gaps.update(range(max(1, lo), min(Q-1, hi)+1))
    return gaps


if __name__ == '__main__':
    values = sorted(interval_pool())
    print(len(values), *values)
