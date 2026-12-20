# Six Gray changes on ten quadrillion cells

[Paper](gray-junction.pdf) · [TeX](gray-junction.tex) · [Interactive comparison in Russian, download and open locally](glyph-neighbours.html) · [Research guide](../)

**Computer-assisted theorem.** Number the 10 × 10 tiles by the sum of separate row and column contributions. Allow an arbitrary permutation of the 100 ranks within each tile. Every aligned decimal square must receive consecutive ranks. Measure the worst Hamming distance across horizontal and vertical neighbours, maximised over all common nonnegative integer offsets added before reflected Gray encoding. In this class the exact minimum is **six at depths 5–8** and at least eight from depth nine on.

The upper bound at depth eight also holds for unrestricted layouts and at offset zero. The lower bounds use the stated separability and uniformity requirements. At depth 50 even an additive numbering of the top 10⁸ × 10⁸ blocks forces a worst step of at least eight under the uniform requirement. Six for arbitrary layouts at depth 50 is open here.

## Что изменилось

На квадрате из 100 триллионов клеток номер складывался из двух чисел, одно зависело от строки, другое от столбца. На квадрате из 10 квадриллионов клеток эта формула теперь задаёт номер плитки 10 × 10. Внутри плитки четыре угла согласуют свои номера с соседями. Это позволило сохранить предел в шесть изменений при увеличении каждой стороны в десять раз.

В файле [d7.txt](../additive/d7.txt) записаны 446 правил для первой раскладки. В [coarse.txt](coarse.txt) записаны 774 правила для второй. Таблицы нельзя менять местами. Для второй раскладки нужен ещё алгоритм заполнения плитки из [layout.py](layout.py). В интерактивную страницу встроены обе таблицы. Картинки всех фигур не хранятся.

## Reproduce

Run in this directory with Python 3.10+ and GCC with C++17 and 128-bit integers. Keep assertions enabled. The two upper-bound checks can be run independently of the exclusion.

```bash
set -euo pipefail
python3 -B verify.py | diff -u verified.txt -
python3 -B audit.py | diff -u audited.txt -
g++ -std=c++17 -O3 -Wall -Wextra exclude.cpp -o exclude
python3 pool.py | ./exclude | diff -u excluded.txt -
```

- [layout.py](layout.py) implements the two-way rank reader and the four-quadrant rule. [coarse.txt](coarse.txt) is an explicit witness. Its header contains depth, x root, y root and rule count. Subsequent lines contain ten (digit, child) pairs, numbered from rule zero. Child −1 represents the singleton zero. See page 2 of the paper.
- [verify.py](verify.py) checks all coarse rules by induction, validates the signed corrections and checks all 441 junctions. It also tests 5,036 round trips. [Output](verified.txt).
- [audit.py](audit.py) traverses both complete coordinate paths. It checks each of the 4,125 tile contexts and counts the edgewise maxima by multiplicity using the same local rule. It finds 15,936,090,138,040,002 edges of cost at most two out of 19,999,999,800,000,000. [Output](audited.txt).
- [pool.py](pool.py) uses integer arithmetic to generate supersets of possible block gaps. [exclude.cpp](exclude.cpp) applies the [additive enumeration and endpoint tests](../additive/) to these supersets. [Output](excluded.txt). A zero in the endpoint columns means that axis survived the test. Every remaining schedule fails on at least one axis.

## Example

```python
from layout import rank, cell, encode, decode

assert rank(99, 0) == 25000100
assert cell(25030804) == (100, 0)
assert (encode(99, 0) ^ encode(100, 0)).bit_count() == 6
t = 10**100
assert decode(encode(99, 0, t), t) == (99, 0)
```

Coordinates start at zero and the side is 100,000,000. The reader returns raw Gray words, with no wraparound or mask. All edge bounds are invariant under a common XOR mask applied after encoding. Counts describe the maximum over offsets for each edge separately. At any fixed offset the mean cost is at most 2.597.

## Representation size

A direct list of 10¹⁴ ranks at 47 bits per rank occupies 587.5 decimal TB. The depth-seven layout instead uses two paths of 10⁷ entries each. Reused subtrees of the paths are stored once. This compact specification works because we choose a structured permutation. It does not encode arbitrary independent drawings or arbitrary permutations.

Run this comparison in the current directory. Sizes exclude the reader, the outline of the artwork and any rendering software.

```python
from pathlib import Path
import lzma
for path in ('../additive/d7.txt', 'coarse.txt'):
    data = Path(path).read_bytes()
    packed = lzma.compress(data)
    assert lzma.decompress(packed) == data
    print(path, len(data), len(packed))
```

The two plain-text sizes are 26,915 and 46,805 bytes. The test run produced XZ streams of 4,020 and 6,408 bytes respectively.

Working draft for Mykyta Yakunin · 20 December 2026. ChatGPT developed the argument and programs. Independent review and a priority assessment are pending. All rights reserved.
