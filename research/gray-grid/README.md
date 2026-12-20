# Shift-uniform Gray labellings of hierarchical decimal grids

**[Current manuscript](manuscript/gray-labellings.pdf)** · [LaTeX source](manuscript/gray-labellings.tex) · [Checksums](SHA256SUMS)

The ten-page manuscript adds an exact endpoint recursion for any integer base in Section 8. The finite exclusions in Sections 4 and 5 use its relaxation. The data and programs are pinned to [a6b8f97](https://github.com/Cybersytener8/A-Googol-of-Glyphs/tree/a6b8f979760450e349ec589f05d45aaeb1f77b77/research/gray-grid). That revision's nine-page note needs one clarification on page 7. Only squares of side at least ten preserve their original **set** of ranks. A single cell can change rank and still forms a one-element interval. The corrected note below and the current manuscript both include this qualification.

Build the manuscript by running `pdflatex -halt-on-error gray-labellings.tex` twice in the manuscript directory. The figure and bibliography are part of the source. The work is public for review. No acceptance or priority claim is made.

## Why additive Gray layouts skip seven

[Earlier note, corrected PDF](gray-grid.pdf) · [LaTeX](gray-grid.tex) · [Additive notes](../zoom/additive/) · [Earlier storage construction](../storage/)

On a square grid of side 10ᵈ the exact worst-case costs for additive decimal layouts at depths 1–8 are **3, 4, 4, 5, 6, 6, 6, 8**. All common nonnegative shifts precede reflected Gray encoding. The lower bounds assume additivity at the cell level.

For the storage application, the frame of each 10 × 10 tile is fixed and its 64 interior ranks may be permuted. Only tile numbers must remain additive. The certificates guarantee **152 bits in every tile** and **20,150,006,538,755 bytes** across the depth-seven grid when each tile uses its own whole-byte capacity. This is a constructive lower bound. The files here describe the code and its verification, and the message resides in the arrangement.

### Quick verification

Run `python3 -B reproduce.py` from this directory with Python 3.10 or later. No packages or network access are needed. A successful run ends with `All four transcripts agree.` To reproduce the additional cap-six row of the paper, see the C++ instructions below. The two implementations share a mathematical reduction. This work is a preprint pending review.

## Инструкция по проверке

Рабочий препринт от 20 декабря 2026 года. Проект Mykyta Yakunin. Математические аргументы, программы и черновик подготовлены с помощью ChatGPT. Приоритет и независимое рецензирование остаются открытыми.

## Что получилось

В аддитивной модели с десятичной иерархией и единым сдвигом, который может быть любым неотрицательным целым, оптимумы для глубин 1–8 равны 3, 4, 4, 5, 6, 6, 6, 8. При большей глубине доказана нижняя граница 8. Речь идёт об оптимуме худшего шага. Отдельные рёбра могут иметь стоимость 7.

В приложении снимаем требование аддитивности внутри плиток глубины 1. Для сетки 10⁷ × 10⁷ каждую из 10¹² плиток можно переставить независимо. В каждой гарантировано 19 полных байт. По отдельности плитки вмещают от 19 до 25 байт. Сумма равна 20 150 006 538 755 байтам. Это достижимая нижняя граница. Сообщение приходится хранить в фактической перестановке. Метаданные, резервирование и защита от ошибок в эту величину не входят.

Прежний эксперимент с шестью порядками обхода давал 14 511 165 752 559 байт. Здесь изменяется также опорная перестановка внутри рамки. Для декодирования нужно пользоваться тем же набором сертификатов, что и при записи.

## Проверка

Python 3.10 или новее, без внешних пакетов. Из каталога с программами выполните одну команду.

```bash
python3 -B reproduce.py
```

В Windows подойдёт `py -3 -B reproduce.py`. Флаг -O отключает проверки и запрещён. Программа сравнивает вывод с файлами в expected. Успешное завершение обозначается строкой «All four transcripts agree.».

- verify.py проверяет деревья и максимальную стоимость каждого типа шага. Файлы d1.txt, d3.txt, d4.txt, d7.txt и d8.txt описаны на стр. 4.
- audit.py заново перечисляет пары множеств, проверяет пути и исключает оставшиеся варианты. Второй способ перебора допускает соседние степени двойки. Он использует ту же математическую лемму. Проверки порогов 2, 3, 4, 5 и 7 достаточны. Дополнительный порог 6 на стр. 5 проверяет exclude.cpp.
- check_tiles.py проверяет сертификаты всех типов плиток, их кратности и точную сумму, затем проверяет запись и чтение. Число 631 800 относится к условиям на пары множеств. Каждое такое условие покрывает все разрешённые перестановки.
- query.py работает с исходными аддитивными нумерациями. Для фактически переставленной плитки используйте tiles.py.

## Пример записи

Координаты плитки начинаются с нуля. В этом примере исходные байты начинаются с нулевого байта. Сдвиг и координаты известны получателю. Список из ста слов кода Грея записан по строкам.

```python
from tiles import capacity, encode, decode

x, y, t = 0, 0, 12345
data = bytes(range(capacity(x, y)))
words = encode(x, y, data, t)
assert decode(x, y, words, t) == data
print(len(data))  # 21
```

## Certificate format

The rows of groups.txt follow the lexicographic order of pairs (X,Y) of ordered leaf digit lists from d7.txt, X first and Y varying faster. Each line has 128 integers. The first 64 are reference offsets for the 8 by 8 interior in row-major order. The remaining 64 give group IDs in the same order. The frame comes from the original tile. The codec visits groups in increasing ID order, with cells in row-major order. The illustration on page 8 renames groups in descending size for display only. All capacities are computed with integers.

## Optional cross-checks and search

Use GCC with C++17 and 128-bit integer support. These commands run in the directory containing the code.

```bash
set -euo pipefail
g++ -std=c++17 -O3 exclude.cpp -o exclude
./exclude | diff -u expected/excluded.txt -
g++ -std=c++17 -O3 expand.cpp -o expand
./expand | diff -u expected/expanded.txt -
```

The first program uses signed digits without adjacent nonzero terms and a forward exit-state dynamic program. The second streams every step along both axes. The Python and C++ programs implement the same mathematical argument.

To explore the search separately, leave the supplied groups.txt unchanged.

```bash
g++ -std=c++17 -O3 -fopenmp search.cpp -o search
python3 -B tiles.py | ./search > candidate.txt
```

The search uses floating-point scores and library shuffle routines. Generated candidates may depend on the platform. Verify any alternative by replacing groups.txt in a separate copy and running check_tiles.py there. The proof uses only the supplied certificate. Rebuild the manuscript with two passes of pdflatex on gray-grid.tex.
