# Six-bit steps on a trillion cells

[Three-page paper](gray-depth-six.pdf) · [TeX](gray-depth-six.tex) · [Terminal lemma, pages 3–6](../six/gray-six.pdf) · [Verification log](checked.txt)

**Theorem, computer-assisted.** On a 1,000,000 × 1,000,000 square, one can use every rank from 0 through 999,999,999,999 exactly once while keeping the ranks in every aligned decimal square consecutive. Every move to a side neighbour changes at most six bits of the masked reflected Gray word. Together with the [previous finite results](../six/), this proves the upper bound through depth six.

**Коротко.** В квадрате из триллиона клеток при любом из шести уровней зума каждый выровненный десятичный квадрат получает сплошной диапазон номеров. У соседей по стороне различаются максимум шесть из сорока позиций. Например, в клетках (8, 5) и (9, 5) стоят номера 75 и 17. В коде Грея до общей маски они дают 110 и 25, а их XOR равен 119. В двоичной записи 1110111 ровно шесть единиц.

This is an existence result for a fixed size. The maximum of six is attained by the supplied implementation. Its optimality, the six-bit conjecture at depth 50 and priority are open here. The [general construction](../six/general.py) uses a different layout.

## Reproduce

Use a 64-bit little-endian Linux host with Python 3.10+, GCC with OpenMP, coreutils and diff. Allow at least 11 GB of free disk and approximately 3 GB of available RAM for the default four workers. The script creates a fresh output directory. To keep another run, supply a new directory name as its first argument.

```sh
sh reproduce.sh
(cd run && python3 ../query.py && python3 ../negative.py)
```

The first command regenerates the arrays, compares their [SHA-256 digests](SHA256SUMS), runs the independent checker and compares its output with [checked.txt](checked.txt). Two builds with different worker counts yielded identical files. The second command runs supplementary tests. The two assertion failures reported by the negative test are expected. They reject a duplicate slot and a permutation with an unsafe sibling interface. The mutations use temporary copies.

| Generated file | Bytes | Contents |
| --- | ---: | --- |
| d6.bin | 4,000,000 | 1,000 × 1,000 little-endian uint32 interval IDs, one per square of side 1,000 |
| level4.bin | 100,000,000 | 100 child slots per parent of side 1,000 |
| level5.bin | 10,000,000,000 | 100 child slots per parent of side 100 |

All positions and parents are in spatial row order. Each slot byte is 1 plus the zero-based slot index. The child ID is 100 times the parent ID plus that index. The ten billion terminal tile IDs specify intervals of length 100. Generated files are excluded from Git. The complete reconstruction recipe fits in the source directory.

## How to audit the claim

The [checker](check.cpp) can be built separately and run inside the directory holding the arrays.

```sh
g++ -std=c++17 -O3 -fopenmp check.cpp -o run/audit
(cd run && OMP_NUM_THREADS=4 ./audit)
```

It checks all permutations and all sibling interfaces. It checks the terminal lemma's overlap and junction conditions, including boundaries between strips. The lemma then gives a simultaneous completion inside the tiles. The disjoint count covers **1,999,998,000,000 edges**. The verifier does not enumerate individual cells or call the generators. Keep assertions enabled.

The generator uses [Python](build.py) with a depth-specific [period choice](layout.py) for the first three subdivisions. The [fourth subdivision](mid.cpp) can rotate three positions when a swap fails. The [fifth subdivision](last.cpp) writes 100 strips in parallel. The larger period at child side 10,000 is certified for this finite construction only. It does not change the period rule in the general theorem.

## Inspect an address

From this source directory after regeneration, try the following Python example.

```python
from query import Board
board = Board("run")
assert board.rank(8, 5) == 75
assert board.rank(9, 5) == 17
assert (board.encode(8, 5) ^ board.encode(9, 5)).bit_count() == 6
assert board.decode(board.encode(999999, 999999)) == (999999, 999999)
```

The [lookup code](query.py) memory-maps both byte tables. [Sample results](queries.txt) exercise the implementation separately from the proof.

Working draft for Mykyta Yakunin, 19 December 2026. All rights reserved.
