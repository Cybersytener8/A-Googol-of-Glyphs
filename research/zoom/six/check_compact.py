"""Regression checks for the analytic bounds. Run with Python 3.10+."""
from collections import Counter
from compact import Compact, compact_run
from general import query
from old import Level, period
from layout import Level as Terminal

if not __debug__:
    raise RuntimeError("enable assertions")


def distance(x, y):
    z = x ^ y
    return (z ^ (z >> 1)).bit_count()


def check_masks():
    masks = set()
    for x in range(512):
        for y in range(x + 1, x + 100):
            if distance(x, y) > 6:
                z = x ^ y
                masks.add((1 << z.bit_length()) - 1 - z)
    assert masks == {42, 74, 82, 84, 85, 86, 90}
    assert distance(21, 64) == 7
    partners = [x for x in range(32, 132) if distance(x, 128) > 6]
    assert partners == [37, 41, 42, 43, 45, 53, 85]
    print("masks", sorted(masks), "partners of 128", partners)


def lines(side, area):
    result = {}
    for i in range(1, side):
        w, j = area, i
        while j % 10 == 0:
            j //= 10
            w *= 100
        result[i] = period(w)
    return result, result


def check_slots(m):
    assert sorted(m.values()) == list(range(100))
    risky = Counter()
    for a in range(100):
        for step in (1, 10):
            b = a + step
            if b >= 100 or (step == 1 and b % 10 == 0):
                continue
            if abs(m[a] - m[b]) <= 26:
                continue
            r, c = divmod(a, 10)
            if step == 10:
                r, c = c, r
            if r in (0, 9):
                assert c in (0, 8)
                risky["corner"] += 1
            elif c in (0, 8):
                risky["rim"] += 1
            else:
                risky["inner"] += 1
    assert risky["inner"] <= 9 and sum(risky.values()) <= 49
    return sum(risky.values())


def test_depth(d):
    starts = {(0, 0): 0}
    counts = []
    for j in range(d - 1):
        side, area = 10**j, 100**(d - j)
        kind = Compact if area == 10000 else Level
        level = kind(side, area, starts, lines(side, area))
        children = {}
        for (x, y), start in starts.items():
            slots = level.tile(x, y)
            if kind == Compact:
                counts.append(check_slots(slots))
            if d <= 3 or kind != Compact:
                for k, v in slots.items():
                    children[10*x+k%10, 10*y+k//10] = start + area//100*v
        starts = children
    print("depth", d, "parents", len(counts), "max candidate interfaces", max(counts))
    if d > 3:
        return
    n = 10**d
    level = Terminal(n//10, 100, starts, lines(n//10, 100))
    board = [-1] * (n*n)
    for (x, y), start in starts.items():
        slots = level.tile(x, y)
        assert sorted(slots.values()) == list(range(100))
        for k, v in slots.items():
            board[(10*y+k//10)*n+10*x+k%10] = start+v
    assert sorted(board) == list(range(n*n))
    for x, y in [(9, 10), (n//2-1, n//3), (n-1, n-2)]:
        rank = board[y*n+x]
        assert query(d, xy=(x, y)) == rank and query(d, rank=rank) == (x, y)
    hist = Counter()
    for i, x in enumerate(board):
        for delta, pos in ((1, i % n), (n, i // n)):
            if pos == n-1:
                continue
            y = board[i+delta]
            cost = distance(x, y)
            if (pos+1) % 10 or (pos+1) % (n//10) == 0:
                assert cost <= 6
            else:
                assert x % 64 == y % 64 and cost in (2, 4, 6, 8)
            hist[cost] += 1
    assert sum(hist.values()) == 2*n*(n-1)
    assert hist[8] <= 490*(n//100)**2 + 2*n*max(0, n//100-10)
    print("all edges", sorted(hist.items()))


if __name__ == "__main__":
    check_masks()
    pool = list(range(7)) + list(range(33, 40)) + list(range(66, 76))
    assert compact_run(pool) == list(range(66, 74))
    for depth in (2, 3, 4):
        test_depth(depth)
