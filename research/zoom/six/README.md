# Six-bit steps through depth five

[Working draft](gray-six.pdf) · [TeX](gray-six.tex) · 19 December 2026. All rights reserved. Independent review and priority assessment are pending. The data directory holds all four certificate files in nine parts of one compressed archive. The companion [eight-bit paper](../eight/gray-eight-direct.pdf) gives the general construction. No third-party Python packages are needed.

## Результат

На сетках от 10 × 10 до 100 000 × 100 000 получена раскладка с максимумом не более шести битов. Внутри каждой десятичной плитки номера образуют сплошной интервал. На первых трёх глубинах проверены все рёбра. На глубинах 4 и 5 используются конечные таблицы, проверка всех границ и лемма о последнем уровне. На странице 4 лемма о несовместимых парах доказана без перебора. Таблицы для глубин 3–5 по-прежнему проверяются программно.

Для гугола построена отдельная раскладка. Все рёбра внутри плиток 10 × 10 и на границах 100 крупнейших плиток стоят не более шести битов. На остальных рёбрах верхняя граница восемь. По доказательству на страницах 7–8 доля рёбер стоимостью восемь строго меньше 3,45%. Рёбер стоимостью семь нет. Оценка шесть для всех рёбер гугола остаётся гипотезой.

## Verify the supplied certificates

Use little-endian Python 3.10+ and a C++17 compiler with assertions enabled. Run these commands from this directory. The first restores 108,040,000 bytes of tables and checks their SHA-256 digests.

    python3 unpack.py
    python3 terminal.py
    g++ -O3 -std=c++17 verify.cpp -o verify
    ./verify
    python3 checks.py
    python3 test_general.py
    python3 check_compact.py

The finite argument uses the proof in [gray-six.pdf](gray-six.pdf) and the table checks in [verify.cpp](verify.cpp). The verifier uses about 410 MB of memory. It reads only integer tables, does not call the generator, and reconstructs each coarser level from the next. The other programs provide regression tests.

| Log | What to check |
| --- | --- |
| [terminal.txt](terminal.txt) | Degree bounds 0, 1 and 7 proved on page 4 |
| [verified.txt](verified.txt) | Full certificate verification at depths 3–5 |
| [checks.txt](checks.txt) | All edges at depths 1–3, 400 round trips and two explicit witnesses |
| [general.txt](general.txt) | Example queries and inversions at depths 6 and 50 |
| [compact.txt](compact.txt) | Seven masks, exact general-layout counts at depths 2 and 3, and interface bounds through depth 4 |

## File format

- d3.bin and d4.bin store a row-major array of little-endian uint32 IDs for the 10 × 10 terminal tiles. Their arrays have sides 100 and 1,000.
- d5.bin has side 1,000 and contains IDs for 100 × 100 tiles. Each of these tiles has 100 children in tiles.bin, in the same parent order. Each child byte is one plus its zero-based offset, in row-major order. The terminal tile ID is 100 times the parent ID plus that offset.
- The rank interval of terminal tile q is [100q,100q+100). The verifier checks all sibling intervals and terminal conditions. It does not store the ten billion final ranks.

## Use the certified examples

    from certified import Board
    board = Board(5)
    word = board.encode(9, 7)
    assert board.decode(word) == (9, 7)
    assert board.rank(9, 7) == 9

Coordinates are zero-based. Ranks define zoom intervals. Displayed labels use reflected Gray coding with a fixed XOR mask that preserves distances and restores the exact prefix. Keep the certificate files beside certified.py.

## General-depth construction

    from general import encode, decode
    word = encode(50, 10**49 - 1, 7)
    assert decode(50, word) == (10**49 - 1, 7)

This separate construction uses the companion eight-bit layout down to squares of side 100. The [penultimate rule](compact.py) selects eight aligned positions with successive slot differences at most 26 along each side. The [terminal rule](layout.py) fills the final tiles. The construction preserves hierarchical rank intervals without any witness tables.

More than 96.55% of edges cost at most six, and all other edges cost eight. On the 1,000 × 1,000 grid this construction has 1,341 eight-bit edges. The certified version at that size has zero. They use different addresses. For addresses from the earlier general construction, use the [first published version](https://github.com/Cybersytener8/A-Googol-of-Glyphs/tree/6c54b5ce92038ab4a2db8047836d8f57e06098fd/research/zoom/six).

## Optional regeneration

Regenerate in a separate copy of the directory because these commands overwrite the binary tables.

    python3 build.py
    g++ -O3 -std=c++17 expand.cpp -o expand
    ./expand
    ./verify

build.py uses the search heuristics from layout.py for up to three subdivisions. expand.cpp supplies the fourth subdivision at depth 5. Successful search is checked by verify.cpp. The search heuristics are not a proof of success at larger depths. Use Board for finite addresses and general.py for a table-free implementation. The script baseline.py reproduces the cost breakdown for the earlier layout.
