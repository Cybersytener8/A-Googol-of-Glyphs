# One layout for every starting rank

[Read the paper](gray-shift.pdf) · [TeX](gray-shift.tex) · [Alignment argument, pp. 4–5](../eight/gray-eight-direct.pdf)

**Theorem, computer-assisted.** For each depth d ≥ 1 choose one permutation of the ranks 0 through 100ᵈ − 1 on a square of side 10ᵈ. It is possible to keep the ranks in every aligned decimal square consecutive and to guarantee at most eight changes on every side-neighbour step after **any common nonnegative integer offset** is added to the ranks before Gray encoding. The permutation is independent of the offset.

## Коротко по-русски

Представьте, что квадратный каталог перенесли в другую часть общей нумерации. Ко всем номерам прибавили одно и то же число, затем заново закодировали их в коде Грея. Раскладку клеток можно выбрать заранее, чтобы при любом таком переносе на одном шаге менялось не больше восьми битов. Все десятичные уровни зума сохраняются. Для больших сдвигов может понадобиться больше разрядов.

Раньше для клеток (300, 1900) и (300, 1899) на сетке 10 000 × 10 000 сдвиг на 6 949 727 увеличивал число изменений с шести до десяти. В новой раскладке для той же пары при любом сдвиге максимум восемь. На отдельной плитке 10 × 10 достаточно двух, и это точный минимум для всех сдвигов вместе.

## Scope

The rank interval of each tile shifts by the same amount. The offset is added before encoding. There is no wraparound and the word length can grow. This question differs from XORing a fixed mask onto all encoded words, which always preserves distances.

For a positive gap g, let w(g) count the nonzero digits of its non-adjacent signed binary expansion. The exact worst step over all offsets is **2w(g) − (g mod 2)**. The proof on page 2 gives an offset attaining the bound. The [separate 10 × 10 template](tile.py) has only power-of-two gaps, so it attains the optimum two for this offset problem. The general recursive code starts with row order and does not optimise depth one.

The earlier [six-bit certificates](../depth6/) and [96.55% bound](../six/) concern other layouts at offset zero. We do not transfer those claims to this layout. Six at arbitrary depth remains open here. The signed-weight formula also gives a target for a stronger problem. For every-offset cost at most six, every edge gap must have signed weight at most three.

## Check the argument

Run from this directory with Python 3.10 or newer and assertions enabled. No third-party packages are needed.

```sh
python3 certificate.py
python3 tile.py
python3 compare.py
python3 tests.py
```

- [certificate.py](certificate.py) is the finite part of the proof. It uses rational arithmetic and does not import the layout. Compare with [certificate.txt](certificate.txt).
- [tile.txt](tile.txt) counts all 180 gaps of the depth-one template. [compare.txt](compare.txt) gives a reproducible example from the earlier layout. Keep the companion eight-bit folder beside this one for that comparison.
- [tests.txt](tests.txt) covers all edges through depth three, 2,000 arbitrary perimeters, local queries and inversions up to depth 50. Each histogram maximises separately over offsets for each edge. One offset need not attain all the maxima.

A second implementation checks the same six inequalities using reciprocal ratios, explicit breakpoints and overlap histograms. Compare with [audit.txt](audit.txt).

```sh
g++ -std=c++17 -O3 audit.cpp -o audit
./audit
```

## Query a cell

```python
from layout import encode, decode, query, worst

a = query(4, xy=(300, 1900))
b = query(4, xy=(300, 1899))
assert (a, b) == (10211505, 10830001)
assert worst(abs(a-b)) == 8
t = 6949727
word = encode(4, 300, 1900, offset=t)
assert decode(4, word, offset=t) == (300, 1900)
```

The implementation returns the raw reflected Gray word of the translated rank. For the exact label prefix at offset zero, XOR the returned word with 100**d // 2 and remove this mask before calling decode.

Working draft for Mykyta Yakunin. Independent review and priority assessment are pending. All rights reserved.
