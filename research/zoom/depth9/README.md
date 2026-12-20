# Six Gray changes on a quintillion cells

[Seven-page note](gray-depth-nine.pdf) · [LaTeX](gray-depth-nine.tex) · [Research guide](../) · [Earlier construction with one free level](../junction/)

**Computer-assisted theorem.** Divide a square of side 10ᵈ into aligned blocks of side 100. Let the number of each block be the sum of a row contribution and a column contribution. Its internal order is free subject to every aligned decimal square receiving a consecutive interval. Take the worst Hamming distance over all side-neighbours and all common integer offsets t ≥ 0 added before reflected Gray encoding. The least possible worst distance in this class is **six at depths 6–9** and **at least eight at depths 10 and above**.

The depth-nine witness also gives an upper bound of six for unrestricted hierarchical layouts, including at offset zero. Optimality under those weaker conditions remains open here. This experiment does not change the original artwork or its viewer.

## Коротко по-русски

Миллиард строк и миллиард столбцов дают 10¹⁸ разных номеров. Отдельно нумеруем блоки 100 × 100. В каждом блоке расставляем сто плиток 10 × 10 по одному из 348 шаблонов с учётом отражений. Четыре плитки в каждом общем углу согласуют номера соседних клеток.

Итоговая раскладка сохраняет все девять уровней зума. При любом общем сдвиге нумерации соседние коды отличаются максимум в шести позициях. Для 67,59% пар с запасом хватает двух изменений. На десятой глубине при том же требовании к номерам блоков уже нельзя гарантировать семь.

## Reproduce the checks

Use Python 3.10+ and GCC with C++17 and 128-bit integers. Run from this directory with assertions enabled. No third-party modules are required.

```bash
set -euo pipefail
python3 -B verify.py | diff -u verified.txt -
python3 -B test.py | diff -u tested.txt -
g++ -O3 -std=c++17 -Wall -Wextra exclude.cpp -o exclude
python3 -B pool.py | ./exclude | diff -u excluded.txt -
python3 -B audit.py | diff -u audited.txt -
```

- [verify.py](verify.py) checks all 1,381 tree rules, 1,320 oriented boards and 48,132 distinct junction tuples. It verifies the signed expansions by repeated halving, independently of the shortcut in the reader. This is the finite part of the upper bound. [Output](verified.txt).
- [test.py](test.py) performs 5,108 address round trips, checks selected neighbouring cells, verifies lossless compression and directly counts all 179,400 edges of a 300 × 300 test instance with virtual outer boundaries. [Output](tested.txt).
- [pool.py](pool.py) enumerates a superset of possible block steps. [exclude.cpp](exclude.cpp) uses the path and endpoint tests from the [additive note](../additive/) to exclude cap five at depth six and cap seven at depth ten. A zero in the endpoint columns of the [output](excluded.txt) denotes an axis that passed that necessary test. Every candidate fails on at least one axis.
- [audit.py](audit.py) is the optional, more memory-intensive frequency check. It streams both axes, groups repeated neighbourhoods and counts each edge once by multiplicity. [Output](audited.txt). Values describe an edge's maximum over offsets. Different edges can attain their maxima at different offsets.

## How to use the layout

```python
from layout import rank, cell, encode, decode

assert rank(99, 0) == 4500
assert cell(13700) == (100, 0)
assert (encode(99, 0) ^ encode(100, 0)).bit_count() == 6
t = 10**100
assert decode(encode(999999999, 123456789, t), t) == (999999999, 123456789)
```

Coordinates start at zero. Ranks run from 0 through 10¹⁸ − 1. Words have no wraparound. The reader uses raw Gray words. Applying a common XOR mask after encoding leaves all distances unchanged. Remove such a mask before calling decode.

## What the files contain

[trees.txt](trees.txt) specifies the two paths for the block numbers. Its header gives height, root indices and rule count. Each rule is a row of ten (digit, child) pairs. A negative index i is a leaf carrying the endpoint labels divmod(−1−i, 100). [patterns.txt](patterns.txt) contains one triple and 64 interior entries per row. The triple specifies the minimum corner and the absolute horizontal and vertical differences. [layout.py](layout.py) reconstructs the perimeter, reflects the board when needed and fills the final level. Pages 2–5 of the note specify the rules.

Together the tables occupy 162,260 bytes as plain text. Separate XZ compression produced 27,708 bytes in the test run. These sizes exclude the reader, graphic template and display software. The tables specify this structured permutation only.

Working draft for Mykyta Yakunin · 20 December 2026. ChatGPT developed the argument and programs. Independent review and priority assessment are pending. All rights reserved.
