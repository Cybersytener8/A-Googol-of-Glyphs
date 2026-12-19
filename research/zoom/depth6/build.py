"""Generate the first three subdivisions using the depth-six periods."""
from array import array
import sys
from layout import Level, period

if not __debug__ or sys.byteorder != 'little':
    raise RuntimeError('Requires a little-endian host and assertions enabled')


def line(i, w):
    while i % 10 == 0:
        w *= 100
        i //= 10
    return period(w)


def build():
    starts = {(0, 0): 0}
    for k in range(3):
        n, area = 10**k, 100**(6-k)
        lines = {i: line(i, area) for i in range(1, n)}
        level = Level(n, area, starts, (lines, lines))
        h = area // 100
        starts = {(10*x+i%10, 10*y+i//10): a + slot*h
                  for (x, y), a in starts.items()
                  for i, slot in level.tile(x, y).items()}
    ids = array('I', (starts[x, y]//h for y in range(1000) for x in range(1000)))
    assert ids.itemsize == 4 and len(ids) == 10**6
    with open('d6.bin', 'xb') as out:
        ids.tofile(out)


if __name__ == '__main__':
    build()
