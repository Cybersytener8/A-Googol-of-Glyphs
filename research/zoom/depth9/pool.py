"""Necessary block gaps with two free levels. Enumerate all high signed terms."""
from itertools import combinations, product


def pool(d, cap):
    B = 10_000
    H = 100**d
    # Dropping bit zero changes the gap by at most one. All other occupied
    # powers lie between 2 and 2*H. Sum of the retained terms can also be 0.
    result = {1}
    powers = [1 << k for k in range(1, H.bit_length()+1)]
    for n in range(1, cap//2+1):
        for terms in combinations(powers, n):
            if any(y == 2*x for x, y in zip(terms, terms[1:])):
                continue
            for signs in product((1, -1), repeat=n-1):
                s = terms[-1]+sum(x*t for x, t in zip(terms, signs))
                a = s//B
                for q in (a-1, a, a+1):
                    if 0 < q < H//B and abs(B*q-s) <= B:
                        result.add(q)
    return sorted(result)


if __name__ == '__main__':
    for d, cap in [(6, 5), (10, 7)]:
        values = pool(d, cap)
        print(d, d-2, cap, len(values), *values, flush=True)
