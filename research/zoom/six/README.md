# Six-bit steps through depth five

Working draft, 19 December 2026. All rights reserved. Independent review and priority assessment are pending. The data directory holds all four certificate files in nine parts of one compressed archive. The companion [eight-bit paper](../eight/gray-eight-direct.pdf) gives the general construction. No third-party Python packages are needed.

## Результат

На сетках от 10 × 10 до 100 000 × 100 000 получена раскладка с максимумом не более шести битов. Внутри каждой десятичной плитки номера образуют сплошной интервал. На первых трёх глубинах проверены все рёбра. На глубинах 4 и 5 используются конечные таблицы, проверка всех границ и лемма о последнем уровне. Эта лемма использует небольшой перебор в terminal.py.

Для гугола построена отдельная раскладка. Все рёбра внутри плиток 10 × 10 и на границах 100 крупнейших плиток стоят не более шести битов. На остальных рёбрах верхняя граница восемь. Доля рёбер стоимостью выше шести строго меньше одной десятой. Оценка шесть для всех рёбер гугола остаётся гипотезой.

## Verify the supplied certificates

Use little-endian Python 3.10+ and a C++17 compiler with assertions enabled. Run these commands from this directory. The first restores 108,040,000 bytes of tables and checks their SHA-256 digests.

    python3 unpack.py
    python3 terminal.py
    g++ -O3 -std=c++17 verify.cpp -o verify
    ./verify
    python3 checks.py
    python3 test_general.py

The finite mathematical claim relies on terminal.py and verify.cpp together with the argument in gray-six.pdf. The other programs check the query implementation, including 400 round trips for the finite version. The expected logs are terminal.txt, verified.txt, checks.txt and general.txt. The verifier uses about 410 MB of memory. It reads only integer tables, does not call the generator, and reconstructs each coarser level from the next.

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

This separate construction uses old.py from the companion gray-eight-direct.pdf for all but the final subdivision, then applies the new terminal rule. It preserves the hierarchical rank intervals. It does not use the finite witness tables. Its worst-case guarantee remains eight, and different layouts can assign different addresses.

## Optional regeneration

Regenerate in a separate copy of the directory because these commands overwrite the binary tables.

    python3 build.py
    g++ -O3 -std=c++17 expand.cpp -o expand
    ./expand
    ./verify

build.py uses the search heuristics from layout.py for up to three subdivisions. expand.cpp supplies the fourth subdivision at depth 5. Successful search is checked by verify.cpp. The search heuristics are not a proof of success at larger depths. Use Board for finite addresses and general.py for a table-free implementation. The script baseline.py reproduces the cost breakdown for the earlier layout.
