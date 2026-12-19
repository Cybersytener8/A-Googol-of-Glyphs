# Eight bits at every decimal scale · Direct proof

Working draft for Mykyta Yakunin. All rights reserved. The direct argument on page 3 replaces the computer-assisted proof of the forbidden-partner lemma. The theorem statement is unchanged. The maximum of five concerns the forbidden-partner graph, not the minimum possible Hamming distance bound. No external review or priority claim is implied.

## Read

- gray-eight-ru.md gives a short introduction in Russian.
- gray-eight-direct.pdf contains the complete argument and examples. The TeX source uses pdfLaTeX.
- layout.py keeps the slot choices of the previous eight-bit version. Only the local query radius changed, from 22 to 13. The article uses the original two rows of thresholds to preserve addresses.

## Reproduce

Extract all files together. Use Python 3.10 or newer with assertions enabled. No packages are required. The tests are supplementary.

    python3 direct.py
    python3 junctions.py
    python3 check.py
    python3 replay.py

The corresponding .txt files record the runs. direct.py does not import the layout implementation. junctions.py deliberately shuffles input intervals to stress inherited sides and mixed junctions. check.py uses the full grid only for small depths. Its depth-six comparison uses two recorded ranks from the older ten-bit layout. replay.py compares the local queries at the original and reduced radii. Run it as a standalone script because it changes the module radius during the check.

## Query

    from layout import encode, decode, query
    d, x, y = 50, 10**49 - 1, 7
    rank = query(d, xy=(x, y))
    assert query(d, rank=rank) == (x, y)
    label = encode(d, x, y)
    assert decode(d, label) == (x, y)

Ranks and coordinates start at zero. Use the rank to compute the interval of a zoom square of side 10**j. With size = 100**j, the interval starts at (rank // size) * size and has length size. Use the label to compare the physical bit patterns.
