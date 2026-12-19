"""A single 10 by 10 pattern that attains two for every rank offset."""
from collections import Counter

BASE = ((2, 0,16,14,15),
        (3, 1,17,18,19),
        (4, 5, 9,10,11),
        (6, 7, 8,12,13),
        (22,23,24,20,21))


def tile(x,y):
    i,j = x//2,y//2
    u,v = (x%2)^(i%2), (y%2)^(j%2)
    return 4*BASE[j][i] + u + 2*v


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("enable assertions")
    board = [tile(i%10,i//10) for i in range(100)]
    assert sorted(board)==list(range(100))
    gaps = Counter(abs(board[i]-board[i-step]) for i in range(100)
                   for step in (1,10) if i>=step and (step==10 or i%10))
    assert sum(gaps.values())==180 and all(k.bit_count()==1 for k in gaps)
    print("absolute rank gaps",sorted(gaps.items()))
