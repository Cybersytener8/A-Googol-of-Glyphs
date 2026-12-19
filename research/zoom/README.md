# How many holes must change when you move one cell?

**Working notes · 19 December 2026 · Mykyta Yakunin**

Start with a square of side 10ᵈ. Put the integers from 0 to 100ᵈ − 1 in its cells, once each. Every aligned decimal square of side 10ʲ must get an unbroken interval of ranks. For instance, every 10 × 10 tile gets exactly 100 consecutive ranks. A step goes up, down, left or right. Its cost counts the hole sites that change.

The hierarchy applies to ranks **before** encoding. For Gray words use the reflected code of the rank with a common XOR mask to recover the exact set of labels. The mask leaves all distances unchanged. Adjacent ranks need not sit next to one another.

## Read the results

1. [The binary optimum](hierarchy.pdf) · [TeX](hierarchy.tex). At depth 50, ordinary binary ranks force a step of at least 327 changes. A matching construction attains 327. Without the interval requirement, two changes suffice on this same square. The unrestricted construction builds on [Note 07](../decimal-grids.pdf).
2. [Eight bits at every decimal scale](eight/gray-eight-direct.pdf) · [TeX](eight/gray-eight-direct.tex) · [Русское введение](eight/gray-eight-ru.md). A Gray layout works at every depth. The proof is analytic and the code supports both address lookup and inversion.
3. [Six-bit steps through depth five](six/gray-six.pdf) · [TeX](six/gray-six.tex) · [Data and verification](six/). The finite layouts have maxima 4, 6, 6, 6 and 6. At depth five the certificate covers 19,999,800,000 edges of a 100,000 × 100,000 grid. Optimality of these maxima remains unknown.

For arbitrary depth d ≥ 2, the last note also refines the eight-bit layout. All edges inside 10 × 10 tiles and across the largest subdivisions cost at most six. The only possible higher cost is eight. Its fraction is at most (n/10 − 10)/(n − 1), where n = 10ᵈ. This upper bound comes from counting boundary lines. The finite certificates do not establish six at depth 50.

## Reproduce the checks

Run the binary check from this directory with Python 3.10 or later and assertions enabled.

```sh
python3 check_hierarchy.py hierarchy-review.zip
```

Compare with [verification.txt](verification.txt). The [binary review package](hierarchy-review.zip) contains the finite patterns and supporting material. For Gray layouts follow the [eight-bit checks](eight/) and [six-bit checks](six/). The latter include the complete compressed tables and a separate C++17 verifier. Use each layout's own decoder because its addresses can differ from earlier versions.

## Earlier Gray constructions

These snapshots preserve the development history. Use the direct proof and the finite certificates above for current claims.

| Review package | What changed |
| --- | --- |
| [Gray zoom](archive/gray-zoom-review.zip) | Initial twelve-bit construction |
| [Gray address](archive/gray-address-review.zip) | Forward and inverse queries |
| [Gray ten](archive/gray-ten-review.zip) | Ten-bit bound |
| [Gray eight](archive/gray-eight-review.zip) | Eight-bit bound with a finite local check |

## Коротко по-русски

Если при увеличении любой десятичный квадрат должен сохранять сплошной диапазон номеров, то на квадрате из гугола клеток при обычной двоичной записи лучший возможный худший шаг меняет 327 битов. В коде Грея удалось ограничить шаг восемью битами на любой глубине. Для первых пяти глубин есть отдельные раскладки с максимумом до шести битов. Для всех 50 уровней вопрос о шести битах на каждом шаге остаётся открытым.

These working notes supplement the [original artwork](../../README.md). Independent review and a priority assessment are pending. All rights reserved.
