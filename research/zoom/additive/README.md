# Why additive Gray layouts skip seven

[Combined preprint and second lower-bound implementation](../../gray-grid/) · [Tile certificates and checks](../../gray-grid/check_tiles.py)

[Six-page note](gray-additive.pdf) · [LaTeX](gray-additive.tex) · [Previous offset theorem](../shift/) · [Research guide](../)

Consider a square of side 10ᵈ. Use each rank from 0 through 100ᵈ − 1 exactly once. Every aligned decimal square at every zoom level must still occupy a consecutive rank interval. Write the rank as A(x) + B(y). Choose one layout and measure the largest Hamming distance across horizontal and vertical neighbours after adding any common integer t ≥ 0 to the ranks and then applying the reflected Gray code. Words can grow. There is no wraparound.

**Computer-assisted theorem.** The best possible worst step in this class skips seven.

| Depth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | ≥ 9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Minimum | 3 | 4 | 4 | 5 | 6 | 6 | 6 | 8 | ≥ 8 |

The depth-seven construction works for all 199,999,980,000,000 edges on a 10,000,000 × 10,000,000 grid. Its upper bound still holds if one drops the additivity requirement or fixes t = 0. The lower bounds require both restrictions. On a single 10 × 10 tile, for example, the [general optimum](../shift/tile.py) is two.

## Коротко по-русски

У каждой строки и каждого столбца есть своё число. Складываем их, получаем номер клетки и записываем его кодом Грея. На каждом уровне зума квадрат должен содержать подряд идущие номера. Начало нумерации можно сдвинуть вперёд на любое число, оставив клетки на месте.

На квадрате из 100 триллионов клеток шести изменений на один шаг хватает, и в этом классе лучше нельзя. Увеличиваем сторону в десять раз, и нужно уже восемь. Семь не бывает оптимумом ни на одной глубине. Для произвольной нумерации или одного фиксированного сдвига нижняя граница требует отдельного доказательства.

## Reproduce the result

Run from this directory using Python 3.10+ and GCC with C++17 and 128-bit integers. Keep assertions enabled. The programs need no external data.

```bash
set -euo pipefail
python3 verify.py | diff -u verified.txt -
g++ -std=c++17 -O3 -Wall -Wextra expand.cpp -o expand
./expand | diff -u expanded.txt -
g++ -std=c++17 -O3 -Wall -Wextra exclude.cpp -o exclude
./exclude | diff -u excluded.txt -
python3 query.py
```

- [verify.py](verify.py) checks the explicit trees by induction, the digit partitions and the offset formula for every gap that occurs. [Expected output](verified.txt).
- [expand.cpp](expand.cpp) traverses both coordinate paths in full, using the differing bits of 3g and g to obtain signed digits. It checks their value and non-adjacency directly. [Expected output](expanded.txt). Both programs count axis steps by their individual worst cost over offsets. Multiply by the side length to count grid edges.
- [exclude.cpp](exclude.cpp) derives the 14 ordered digit pairs from scratch. It eliminates proposed caps 2 through 7 with necessary path and endpoint conditions. [Expected output](excluded.txt). A zero in the endpoint columns means that the axis survived. Every surviving schedule from the path test must fail on at least one axis in the endpoint test.
- [query.py](query.py) checks round trips, sampled neighbours and zoom intervals. The mathematical guarantees come from the preceding checks and the arguments in the note.

## Look up a cell

```python
from query import Layout

grid = Layout(7)
assert grid.rank(49, 0) == 100000429
assert grid.cell(100005101) == (50, 0)
assert (grid.encode(49, 0) ^ grid.encode(50, 0)).bit_count() == 6
t = 10**100
assert grid.decode(grid.encode(49, 0, t), t) == (49, 0)
```

Coordinates start at zero. The reader returns raw Gray words. At offset zero one can XOR all words with ⌊100ᵈ / 2⌋ to recover the exact catalogue prefix, as in the [earlier grid notes](../../decimal-grids.pdf). Undo the mask before decoding.

## Certificate format

The first line gives depth, x root, y root and rule count. Each subsequent line has ten (digit, child) pairs in spatial order. Rule numbers begin at zero. Each child is an earlier rule or −1 for a singleton of value zero. The digit gives the leading base-100 contribution. See pages 3–4 of the note for the complete specification.

The witnesses are [d1](d1.txt), [d3](d3.txt), [d4](d4.txt), [d7](d7.txt) and [d8](d8.txt). For an intermediate depth the reader takes the first aligned square of the next larger witness and removes its rank prefix. The resulting coordinates can differ from those of earlier constructions.

Working draft for Mykyta Yakunin · 20 December 2026. ChatGPT developed the argument and programs. Independent review and priority assessment are pending. All rights reserved.
