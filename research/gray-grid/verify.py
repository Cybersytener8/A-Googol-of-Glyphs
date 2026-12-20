"""Check all upper bounds by induction on the certificate lines, using integers."""
from collections import Counter
from pathlib import Path

if not __debug__:
    raise RuntimeError("enable assertions")
ROOT = Path(__file__).resolve().parent
OPT = (0, 3, 4, 4, 5, 6, 6, 6, 8)


def cost(delta):
    """Upper bound by signed additions and a matching explicit pair."""
    assert delta > 0
    positive = negative = 0
    place, n = 1, delta
    while n:
        if n % 2:
            if n % 4 == 1:
                positive += place
                n -= 1
            else:
                negative += place
                n += 1
        place *= 2
        n //= 2
    assert positive-negative == delta and not (positive & negative)
    mask = positive | negative
    assert not (mask & (mask >> 1))
    bound = 2*mask.bit_count() - (delta % 2)
    assert (mask ^ (mask >> 1)).bit_count() == bound
    return bound


def verify(d):
    lines = (ROOT/f"d{d}.txt").read_text().splitlines()
    depth, x, y, size = map(int, lines[0].split())
    assert depth == d and len(lines) == size+1
    # Each record gives the height, first value, last value, gap histogram
    # and the low-to-high sequence of sorted digit sets.
    summaries = {-1: (0, 0, 0, Counter(), ())}
    for i, line in enumerate(lines[1:]):
        tokens = list(map(int, line.split()))
        assert len(tokens) == 20
        pairs = list(zip(tokens[::2], tokens[1::2]))
        digits = tuple(sorted(tokens[::2]))
        assert len(set(digits)) == 10 and digits[0] == 0 and digits[-1] < 100
        gaps = Counter()
        for j, (a, child) in enumerate(pairs):
            assert -1 <= child < i
            level, left, right, subgaps, sets = summaries[child]
            if j == 0:
                below = sets
                first = left+a*100**level
            else:
                assert below == sets
                delta = abs(last-(left+a*100**level))
                assert delta > 0
                gaps[delta] += 1
            gaps.update(subgaps)
            last = right+a*100**level
        height = len(below)+1
        assert sum(gaps.values()) == 10**height-1
        summaries[i] = (height, first, last, gaps, below+(digits,))

    assert 0 <= x < size and 0 <= y < size
    assert summaries[x][0] == summaries[y][0] == d
    for a,b in zip(summaries[x][4],summaries[y][4]):
        assert sorted(u+v for u in a for v in b) == list(range(100))
    hist = Counter()
    for root in (x,y):
        for gap, count in summaries[root][3].items():
            hist[cost(gap)] += count
    assert max(hist) == OPT[d] and sum(hist.values()) == 2*(10**d-1)
    print(f"d={d} rules={size} max={max(hist)} grid_edges={10**d*sum(hist.values())}")
    print("  axis steps by edgewise maximum", sorted(hist.items()))


if __name__ == "__main__":
    for depth in (1,3,4,7,8):
        verify(depth)
