# How many holes must change when you move one cell?

**Working notes · 20 December 2026 · Mykyta Yakunin**

Start with a square of side 10ᵈ. Put the integers from 0 to 100ᵈ − 1 in its cells, once each. Every aligned decimal square of side 10ʲ must get an unbroken interval of ranks. For instance, every 10 × 10 tile gets exactly 100 consecutive ranks. A step goes up, down, left or right. Its cost counts the hole sites that change.

The hierarchy applies to ranks **before** encoding. For Gray words use the reflected code of the rank with a common XOR mask to recover the exact set of labels. The mask leaves all distances unchanged. Adjacent ranks need not sit next to one another.

## Read the results

1. [The binary optimum](hierarchy.pdf) · [TeX](hierarchy.tex). At depth 50, ordinary binary ranks force a step of at least 327 changes. A matching construction attains 327. Without the interval requirement, two changes suffice on this same square. The unrestricted construction builds on [Note 07](../decimal-grids.pdf).
2. [Eight bits at every decimal scale](eight/gray-eight-direct.pdf) · [TeX](eight/gray-eight-direct.tex) · [Русское введение](eight/gray-eight-ru.md). A Gray layout works at every depth. The proof is analytic and the code supports both address lookup and inversion.
3. [Six-bit steps through depth five](six/gray-six.pdf) · [TeX](six/gray-six.tex) · [Data and verification](six/). The finite layouts have maxima 4, 6, 6, 6 and 6. At depth five the certificate covers 19,999,800,000 edges of a 100,000 × 100,000 grid. Later layouts improve the bounds at depths one through four.
4. [Six-bit steps on a trillion cells](depth6/gray-depth-six.pdf) · [TeX](depth6/gray-depth-six.tex) · [Reproduction and queries](depth6/). At depth six a computer-assisted certificate extends the same upper bound to a 1,000,000 × 1,000,000 square. The proof covers all 1,999,998,000,000 side-neighbour pairs.
5. [Why additive Gray layouts skip seven](additive/gray-additive.pdf) · [TeX](additive/gray-additive.tex) · [Certificates, checks and queries](additive/). At depth seven a 26,915-byte file specifies a layout of 100 trillion cells. Six changes suffice for every starting rank. If the rank must be a sum of separate row and column contributions and one layout must work for all offsets, the exact minima are **3, 4, 4, 5, 6, 6, 6, 8** at depths 1–8. At every greater depth the same restrictions force at least eight.
6. [Six Gray changes on ten quadrillion cells](junction/gray-junction.pdf) · [TeX](junction/gray-junction.tex) · [Checks, queries and demonstration](junction/). The number of each 10 × 10 tile is additive. Its internal order can vary. The exact uniform optimum in this class is six at depths 5–8 and at least eight from depth nine on. At depth 50 even additive numbering of the top 10⁸ × 10⁸ blocks forces at least eight under the uniform requirement.
7. [Six Gray changes on a quintillion cells](depth9/gray-depth-nine.pdf) · [TeX](depth9/gray-depth-nine.tex) · [Certificates, checks and queries](depth9/). With additive numbering of 100 × 100 blocks and two levels free inside, the exact uniform optimum is six at depths 6–9 and at least eight from depth ten on. The depth-nine construction keeps over 67.59% of all steps within two changes for every offset.
8. [Seven additive levels can force eight Gray changes](phase/gray-phase.pdf) · [TeX](phase/gray-phase.tex) · [Checks and queries](phase/). The exact uniform optimum at depth 12 with additive numbers on blocks of side 100,000 is eight. One offset forces at least 62.5 billion edges to cost at least eight. A scale window gives infinitely many examples.

[The revised permutation construction](../gray-grid/) uses the depth-seven layout in item 5. It stores at least 152 bits per tile, or 20,150,006,538,755 bytes using whole bytes independently. The [earlier 14.51 TB construction](../storage/tile-storage.pdf) remains available.

## What if the starting rank changes?

[One layout for every starting rank](shift/gray-shift.pdf) · [TeX](shift/gray-shift.tex) · [Proof check and examples](shift/). For any depth one can choose a single layout that preserves all zoom intervals and changes at most eight bits per step for **every** nonnegative offset added before Gray encoding. The proof uses 272 finite cases for the matching argument. A separate 10 × 10 pattern has optimal uniform maximum two. The offset can increase the word length.

## How often are eight changes needed?

The [general construction](six/general.py) keeps **more than 96.55%** of steps within six changes for any depth, including 50. Every remaining step costs eight. This bound counts the interfaces that could produce an eight-bit step. The actual fraction can be much smaller.

On each square of side 100, at most 49 of the 180 interfaces between its children can contribute. Each has ten edges. Counting the remaining grid lines gives an upper bound of (0.0345n − 10)/(n − 1) on the fraction of eight-bit steps when n = 10ᵈ and d ≥ 3. See [pages 7–8](six/gray-six.pdf#page=7) for the analytic argument. At depths one and two the fraction is zero.

On the 1,000 × 1,000 grid the general construction has [1,341 eight-bit edges](six/compact.txt) among 1,998,000. The [certified layout](six/checks.txt) on the same grid has none. The latter uses a separate choice of rank intervals. Whether six suffices for every edge at depth 50 is open here.

## Reproduce the checks

Run the binary check from this directory with Python 3.10 or later and assertions enabled.

```sh
python3 check_hierarchy.py hierarchy-review.zip
```

Compare with [verification.txt](verification.txt). The [binary review package](hierarchy-review.zip) contains the finite patterns and supporting material. For Gray layouts follow the [eight-bit checks](eight/) and [six-bit checks](six/). For depths up to five the tables are compressed in the repository. For [depth six](depth6/) the script regenerates the 10.104 GB of data locally and checks all three digests before running the C++17 verifier. Use each layout's own decoder because its addresses can differ from earlier versions.

## Earlier Gray constructions

These snapshots preserve the development history. Use the direct proof and the finite certificates above for current claims.

| Review package | What changed |
| --- | --- |
| [Gray zoom](archive/gray-zoom-review.zip) | Initial twelve-bit construction |
| [Gray address](archive/gray-address-review.zip) | Forward and inverse queries |
| [Gray ten](archive/gray-ten-review.zip) | Ten-bit bound |
| [Gray eight](archive/gray-eight-review.zip) | Eight-bit bound with a finite local check |

## Коротко по-русски

Если при увеличении любой десятичный квадрат должен сохранять сплошной диапазон номеров, то на квадрате из гугола клеток при обычной двоичной записи лучший возможный худший шаг меняет 327 битов. В коде Грея на любой глубине более 96,55% шагов меняют до шести битов включительно. Остальные меняют восемь. На глубинах от 1 до 7 [хватает шести битов](additive/) при любом общем неотрицательном сдвиге нумерации. На глубине 8 для номеров вида A(x) + B(y) точный минимум равен восьми. Если так нумеровать только плитки 10 × 10, [точный минимум снижается до шести](junction/). Если отдельно нумеровать блоки 100 × 100, [шести хватает и на девятой глубине](depth9/). Для всех 50 уровней вопрос о шести битах на каждом шаге остаётся открытым. [Отдельная конструкция](shift/) сохраняет предел восемь при любом общем неотрицательном сдвиге нумерации.

These working notes supplement the [original artwork](../../README.md). Independent review and a priority assessment are pending. All rights reserved.
