"""Standalone audit. No imports from the original proof companion.

The local and cap tests below use only Python's standard library. The
differential tests call direct_grid as a black box and compare against a
separate row enumeration, literal binary words and direct permutation checks.
"""
from itertools import product
from random import Random


def local():
    # Independent neighbourhoods around chain i, row j and diagonal i+j.
    # Each 4-window may contain no spike or one spike at any offset.
    def windows(start):
        return [dict.fromkeys(range(start, start+4), 0) | {k: 1}
                for k in range(start, start+5)]
    tally = {}
    for iwin, jwin, diag in product(windows(-2), windows(-1), windows(-1)):
        # Absolute origins are irrelevant. Use the same row and position
        # origin for the two rows; update each list by its actual length.
        placed = {}
        for a in (-1, 0, 1):
            before = {-1: iwin[-1]-diag[-1], 0: 0, 1: diag[0]-iwin[0]}[a]
            for b in (0, 1):
                size = 1+diag[a+b]
                center = b*(diag[0]-jwin[0])
                start = {-1: center-size, 0: center, 1: center+1+diag[b]}[a]
                positions = list(range(before, before+size))
                if all(jwin[b-d] <= iwin[a-d] for d in (0, 1)):
                    positions.reverse()
                for dx, k in enumerate(positions):
                    assert (start+dx, b) not in placed
                    placed[start+dx, b] = a, k
                before += size
        for x in range(1+diag[0]):
            a, k = placed[x, 0]
            for xx, yy in [(x+1, 0), (x, 1)]:
                u, v = placed[xx, yy]
                key = (yy, u-a, v-k)
                tally[key] = tally.get(key, 0)+1
                assert abs(u-a) <= 1 and 1 <= abs(u-a)+abs(v-k) <= 2
                assert not yy or v >= k
    print('Local edges, including both choices for the outer flag:', sum(tally.values()))


def caps():
    # Transcription of the table in Note 03, in (c,z,r) order.
    def endpoints(parity, matched):
        if matched and parity:
            rows = ['010 000 100 101', '110 111 011 001']
        elif parity:
            rows = ['010 000 001 011', '110 100 101 111']
        else:
            rows = ['000 010 011 001', '100 110 111 101']
        paths = [[int(v, 2) for v in row.split()] for row in rows]
        assert sorted(sum(paths, [])) == list(range(8))
        for c, path in enumerate(paths):
            assert path[0] == 4*c+2*parity
            assert all((x ^ y).bit_count() == 1 for x, y in zip(path, path[1:]))
        return [path[-1] for path in paths]
    for parity in (0, 1):
        x, y = endpoints(parity, False)
        assert x ^ y == 4
        assert endpoints(parity, True)[1] == endpoints(1-parity, True)[0]
    # The pairs across the top bit have the SAME numerical parity for a>=2.
    assert (0 ^ 4).bit_count() == 1 and 0 % 2 == 4 % 2
    assert endpoints(0, True)[1] != endpoints(0, True)[0]
    print('Join paths checked. Replacing weight parity by address parity fails.')


def reference(m, n, w, B, grid=None):
    # Construct the spike list literally, no boundary formula, H or rank search.
    q = w//B
    d, extra = divmod(m-w, q)
    marks = [False]*w
    remainder = 0
    for p in range(q):
        for k in range(d):
            marks[p*B+4*k+3] = True
        remainder += extra
        if remainder >= q:
            marks[(p+1)*B-1] = True
            remainder -= q
    assert sum(marks) == m-w
    offsets = [0]*w
    costs = [0]*3
    if grid:
        names = [grid.order.name(i) for i in range(w)]
        assert sorted(names) == list(range(w))
        seen = bytearray(m*n)
    for j in range(n):
        row = []
        for i in range(w):
            positions = [offsets[i]]
            if marks[(i+j) % w]:
                positions.append(offsets[i]+1)
                if not any(marks[(j-z) % w] and not marks[i-z] for z in (0, 1)):
                    positions.reverse()
            offsets[i] += len(positions)
            for k in positions:
                x = len(row)
                word = (i, k)
                if grid:
                    high = (k ^ (k//2)) ^ ((m*n//w)//2)
                    word = high*w+names[i]
                    assert not seen[word]
                    seen[word] = 1
                    if w == 1024 or (x + m*j) % 997 == 0:
                        assert grid.encode(x, j) == word
                        assert grid.decode(word) == (x, j)
                for old in ([row[-1]] if x else [])+([prev[x]] if j else []):
                    cost = (old ^ word).bit_count() if grid else abs(old[0]-i)+abs(old[1]-k)
                    assert cost in (1, 2)
                    costs[cost] += 1
                row.append(word)
        assert len(row) == m
        prev = row
    assert sum(costs) == 2*m*n-m-n
    base, r = divmod(m*n, w)
    assert sum(offsets) == m*n and offsets.count(base+1) == r and offsets.count(base) == w-r
    assert all(len(set(offsets[i:i+B])) == 1 for i in range(0, w, B))
    if grid:
        assert all(seen)
    return costs[1:]


def reversal(subject):
    count = 0
    for a in range(1, 8):
        q = 1 << a
        for length in range(q+1):
            stage = list(range(q))
            for k in range(a):
                for residue in range(1 << k):
                    members = list(range(residue, length, 1 << k))
                    if len(members) % 2 == 0:
                        for i, j in zip(members[::2], members[1::2]):
                            stage[i], stage[j] = stage[j], stage[i]
                for position, original in enumerate(stage):
                    assert subject.flip_prefix(original, length, a, k+1) == position
                    assert subject.flip_prefix(position, length, a, k+1, True) == original
                    count += 1
            assert stage == list(reversed(range(length)))+list(range(length, q))
    print('Reversal stage checks:', count)


def orders(subject):
    count = 0
    for a in range(2, 6):
        B = 1 << (4*(9*a+2)-1).bit_length()
        q = 1 << a
        for K in range(1, q//2):
            for t in range(1, K+1, 2):
                order = subject.BlockOrder(a, B, t, K)
                seen = set()
                previous = order.name(q*B-1)
                for i in range(q*B):
                    u = order.name(i)
                    assert 0 <= u < q*B and u not in seen
                    assert (previous ^ u).bit_count() == 1 and order.index(u) == i
                    assert (u < K*B) == ((i//B*t) % q >= q-K)
                    seen.add(u)
                    previous = u
                count += 1
    print('Complete specialized cycles:', count)


def stress(subject):
    rng = Random(20261218)
    grid = subject.Grid()
    o = grid.order
    q, B = o.Q, o.B
    assert (grid.width, grid.height) == (10**50, 10**51)
    assert o.K*B == grid.m*grid.n % (q*B)
    assert o.K == (grid.n//B)*o.t % q
    # Hit both sides of each piece of the permutation, every reversal
    # boundary, both lanes, the join layers and every low-level port.
    rs = {(c+delta) % q for c in (0, o.K, o.t, o.K-o.t, q//2, q-o.L, q-o.t)
          for delta in (-1, 0, 1)}
    ps = {((r-o.K)*pow(o.t, -1, q)) % q for r in rs}
    ps.update([0, q-1])
    cycle_count = 0
    for p in sorted(ps):
        prev = o.name((p*B-1) % (q*B))
        for i in range(p*B, p*B+B):
            v = o.name(i)
            assert o.index(v) == i and (prev ^ v).bit_count() == 1
            assert (v < o.K*B) == (p*o.t % q >= q-o.K)
            prev = v
            cycle_count += 1
    print('Full-size Gray edges:', cycle_count)
    N = grid.width*grid.height
    for r in [0, 1, N-2, N-1, (grid.C*grid.W << 89)-1, grid.C*grid.W << 89] + [
            rng.randrange(N) for _ in range(500)]:
        assert grid.encode(*grid.decode(r)) == r
    cells = {(x, y) for x in [0, grid.width-2, grid.width-1]
             for y in [0, grid.height-2, grid.height-1]}
    for _ in range(500):
        x = rng.randrange(1, grid.m) << 50
        y = rng.randrange(1, grid.n) << 39
        cells.update([(x-1, y-1), (x, y), (rng.randrange(grid.width), rng.randrange(grid.height))])
    costs = [0, 0, 0]
    for x, y in sorted(cells):
        v = grid.encode(x, y)
        assert 0 <= v < N and grid.decode(v) == (x, y)
        for xx, yy in [(x+1, y), (x, y+1)]:
            if xx < grid.width and yy < grid.height:
                cost = (v ^ grid.encode(xx, yy)).bit_count()
                assert cost in (1, 2)
                costs[cost] += 1
    print('Full-size cell edges (targeted), costs 1 and 2:', costs[1:])
    for func, args in [(grid.encode, (-1, 0)), (grid.encode, (0, -1)),
                       (grid.encode, (0, grid.height)), (grid.encode, (grid.width, 0)),
                       (grid.decode, (-1,)), (grid.decode, (N,))]:
        try:
            func(*args)
        except ValueError:
            continue
        raise AssertionError(args)


def main():
    if not __debug__:
        raise RuntimeError('enable assertions')
    local()
    caps()
    for m, n, w, B, expected in [
            (137, 64, 128, 32, (14323, 3012)), (273, 128, 256, 64, (57763, 11724)),
            (551, 192, 512, 64, (170745, 40096)), (1095, 128, 1024, 128, (229985, 49112))]:
        assert reference(m, n, w, B) == list(expected)
    print('All four original edge histograms recovered without the routing code.')
    import direct_grid as subject
    reversal(subject)
    orders(subject)
    for a, B, m, n in [(3, 128, 1097, 384), (4, 256, 4387, 1792)]:
        w = B << a
        assert (m-1).bit_length()+(n-1).bit_length() > (m*n-1).bit_length()
        g = subject.Grid(m, n, a, B, 0, 0)
        counts = reference(m, n, w, B)
        assert counts == reference(m, n, w, B, g)
        print('Exhaustive', m, n, 'costs 1 and 2:', counts)
    stress(subject)
    print('Audit passed.')


if __name__ == '__main__':
    main()
