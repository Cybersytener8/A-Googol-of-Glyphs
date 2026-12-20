# Writing data with glyphs

A small generator specifies a reference collection. Storing a message requires recording which drawing or which order was chosen. These two experiments use different alphabets and give different guarantees.

## One glyph from the googol catalogue

[Capacity and proof](hole-storage.pdf) · [TeX](hole-storage.tex) · [Offline reader and writer](glyph-storage.html) · [Example drawing](example.svg)

Download the HTML file and open it locally. Enter text or select a file of up to 4,000 bytes. Save the SVG, reload the page and use **Прочитать SVG**. The reader recovers the bytes from the ordered paths. The example decodes to **Привет из Тронхейма!** The buttons simulate one or two changed hole sites. The unmodified export format is required. Reformatting an SVG can prevent import. No photograph recognition, authentication or encryption is included. File names and types are external.

For ordinary binary labels from 0 to 10¹⁰⁰ − 1, the maximum fixed payload in whole bits is 332, 331, 323 and 322 for minimum distances 1, 2, 3 and 4 respectively. The demonstration uses a shortened extended Hamming code. Each glyph carries up to 40 bytes, a length marker and a continuation flag. One changed site per glyph is corrected and two detected. Larger errors and missing or reordered glyphs can go unnoticed.

Run `node test.cjs` to test the embedded JavaScript, SVG round trips, simulated controls and all 333 single and 55,278 double changes on a full test word.

## Revised permutation construction

The [combined preprint and code](../gray-grid/) improve the guaranteed minimum from 81 to 152 bits per tile. The new reference permutations yield 20,150,006,538,755 bytes using complete bytes in each tile. Use the [new codec](../gray-grid/tiles.py) with its matching certificate. The original codec below uses a different grouping. The single-glyph format is unchanged.

## Original permutation construction for 100 trillion glyphs

[Construction and illustrated example](tile-storage.pdf) · [TeX](tile-storage.tex) · [Python codec](order.py) · [Verifier](check_order.py) · [Results](order-results.txt)

The [depth-seven reference order](../zoom/additive/) has 10¹² tiles of side ten. In each, keep all 36 frame cells fixed. Permute the 64 interior cells within verified groups. Each rank remains unique, every decimal zoom interval survives and every side-neighbour step changes at most six Gray bits for every common nonnegative offset. The full cell order can lose additivity. The tile numbers retain it.

Each tile admits at least 81 independent bits. The fixed mode uses ten bytes. In variable mode whole bytes per tile total **14,511,165,752,559** across the grid. This is a constructive lower bound. Storing the chosen permutations still requires space for the message. This mode assumes ordered, intact tiles and gives no error correction.

Run these commands from this directory with Python 3.10 or later and assertions enabled.

```sh
python3 -B ../zoom/additive/verify.py
python3 -B check_order.py
python3 -B order.py
```

```python
from order import capacity, encode, decode

x, y = 0, 0  # tile coordinates, each from 0 through 999999
words = encode(x, y, 'Дырки'.encode())
assert decode(x, y, words).decode() == 'Дырки'
data = bytes(range(capacity(x, y)))
words = encode(x, y, data, offset=123, variable=True)
assert decode(x, y, words, offset=123, variable=True) == data
```

## Коротко по-русски

В первом опыте сообщение выбирает отверстия. Во втором все фигуры уже есть, а сообщение выбирает их порядок. В исходных 26 915 байтах записано правило построения базовой раскладки. Для хранения произвольного сообщения нужно сохранить и выбранные перестановки. Оба расчёта описывают вместимость при точно известных позициях.

Working notes for Mykyta Yakunin. All rights reserved.
