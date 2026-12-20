# A Googol of Glyphs

*Mykyta Yakunin · A Finite Procedural Artwork Beyond Its Display · December 2026*

**[Read the illustrated paper (v5, PDF)](googol-of-glyphs-v5.pdf)** · [Open the observatory](https://cybersytener8.github.io/A-Googol-of-Glyphs/) · [LaTeX source](googol-of-glyphs-v5.tex) · [Grid research](research/zoom/)

**[Shift-uniform Gray labellings of hierarchical decimal grids](research/gray-grid/manuscript/gray-labellings.pdf)** · [Verification package](research/gray-grid/) · [Certificate checks](research/gray-grid/expected/)

The new paper combines the exact additive optima through depth eight with a separate construction for encoding information in tile permutations. The code and certificates are public for review.

Imagine punching holes in a paper cutout and handing it to someone who can turn it over. Could they tell which cutout you gave them, even if there were a googol of them?

This artwork gives every one of **10¹⁰⁰ figures** a place in a single square. Each figure has the same deliberately phallic outline. Its holes encode its address. The program can draw any requested figure without storing a list of them all.

## Start with a cutout

Open [rank 5](https://cybersytener8.github.io/A-Googol-of-Glyphs/#r=5) and select **Proof Mono**. Read the first row from left to right. The sites are worth 1, 2, 4, 8 and so on. The two open sites give 1 + 4 = 5. Open the second site as well and the address becomes 7.

Try [rank 1](https://cybersytener8.github.io/A-Googol-of-Glyphs/#r=1) and [rank 256](https://cybersytener8.github.io/A-Googol-of-Glyphs/#r=256). They look like mirror images. The template shifts the hole grid one thousandth of a cell to the right. Flip one figure over and the centres miss by two thousandths. Page 3 shows why this rules out every possible mirror match.

## What the paper proves

| Question | Result | Page |
| --- | --- | --- |
| How many sites are necessary? | Exactly 333 for a fixed outline and fixed binary hole sites. At most 332 can be open at once. | 2, 8 |
| Could any two shapes match? | All 10¹⁰⁰ connected components are distinct even after any rigid motion or reflection. | 3 |
| Can neighbours disagree at every site? | Exactly one pair sharing a cell edge does. Compare the [left](https://cybersytener8.github.io/A-Googol-of-Glyphs/#r=8749002899132047697490008908470485461412677723572849745703082425639811996797503692894052708092215295) and [right](https://cybersytener8.github.io/A-Googol-of-Glyphs/#r=8749002899132047697490008908470485461412677723572849745703082425639811996797503692894052708092215296) cells. | 4 |
| How often do neighbours differ at just one or two sites? | About 70% of horizontal pairs and 23% of vertical pairs. A vertical move always changes at least two sites. | 5–6 |
| Can the rank cutoff force extra edits? | No. Close unwanted holes before opening new ones. Every intermediate rank is valid. | 5 |
| How much ink covers the square? | Approximately 15.08985267%. The formula applies at all 50 subdivision levels. | 7 |
| How many different areas occur? | Exactly 333. About 90.97% of figures have 150 to 180 holes. | 8 |

![A map of average ink coverage, a group of 100 cutouts and a single enlarged figure](figure1.png)

*Three views of the same construction from the earlier edition. The map stretches a difference of about 0.0304 percentage points over the colour scale.*

## Writing information with glyphs

[Try the offline writer](research/storage/glyph-storage.html) · [Example SVG](research/storage/example.svg) · [Instructions and tests](research/storage/)

- **Choose the holes.** A single glyph from the googol catalogue carries up to 40 bytes while correcting one changed site and detecting two. [Exact bit capacities](research/storage/hole-storage.pdf).
- **Choose the order.** On the grid of 100 trillion cells, permuting tile interiors independently stores **20,150,006,538,755 bytes** with 19–25 whole bytes per tile. The arrangement carries the message. Every aligned decimal square remains an interval, and the six-change guarantee survives. [Revised construction and codec](research/gray-grid/) · [Earlier 14.51 TB construction](research/storage/tile-storage.pdf).

## Research notes · Keeping the zoom levels

Can we rearrange the square so that neighbours differ in only a few holes **and** every aligned decimal zoom square still contains a consecutive interval of ranks? The rank determines the zoom interval. Its encoded word determines the holes. The observatory still shows the original artwork.

| Square and encoding | Worst step | Evidence |
| --- | --- | --- |
| One googol, ordinary binary ranks | Exactly **327** in the best layout | [Matching lower bound and construction](research/zoom/hierarchy.pdf) |
| Any depth, reflected Gray encoding | **At most 8** | [Direct proof](research/zoom/eight/gray-eight-direct.pdf) |
| Depths 1–9, reflected Gray encoding, every common offset | **At most 6** | [A quintillion cells](research/zoom/depth9/gray-depth-nine.pdf) · [Code and checks](research/zoom/depth9/) |

**Can we number rows and columns separately and add their contributions?** The [additive layout](research/zoom/additive/) on a 10,000,000 × 10,000,000 grid keeps all 199,999,980,000,000 neighbouring pairs within six changes. Among additive layouts required to work for every common nonnegative offset, the exact optima at depths 1–8 are **3, 4, 4, 5, 6, 6, 6, 8**. The jump to eight applies only under these restrictions.

**What if the sum determines only the number of a 10 × 10 tile?** The [junction construction](research/zoom/junction/) gives six changes at depth eight. More than 79.68% of all steps cost at most two under every offset. With additive tile numbers and arbitrary orders inside each tile, the exact uniform optimum is six at depths 5–8 and at least eight from depth nine on.

**What if only the 100 × 100 blocks use this rule?** The [two free levels construction](research/zoom/depth9/) reaches a billion rows by a billion columns. For additive block numbers the exact uniform optimum is six at depths 6–9 and at least eight from depth ten on. Whether a more general layout can achieve six at depth ten is open here.

**Do seven additive levels always allow six changes?** With five free levels inside each block, the [depth-twelve counterexample](research/zoom/phase/) gives an exact optimum of eight over all common offsets. The same obstruction occurs at infinitely many scales.

At depth 50 the [refined Gray layout](research/zoom/six/gray-six.pdf#page=7) keeps **more than 96.55%** of steps within six changes. The remaining steps cost eight. This guarantee holds at every depth. Whether **all** steps can stay within six at that depth remains open here. The two-change result below allows ranks to move freely across zoom squares.

**What if the catalogue starts at a different number?** [One layout for every starting rank](research/zoom/shift/gray-shift.pdf) gives a single arrangement at each depth that keeps every step within eight changes for any common nonnegative offset added before Gray encoding. Word length may grow. The proof uses a [small finite check](research/zoom/shift/).

[Research guide, earlier versions and reproducibility instructions](research/zoom/)

## Research notes · The ten-googol grid

Can we arrange **10¹⁰¹ glyphs** in a rectangle of 10⁵⁰ columns and 10⁵¹ rows so that a move to any side neighbour changes at most two hole sites? Each integer from 0 through 10¹⁰¹ − 1 must occur exactly once, encoded at 336 sites.

**[Two bits suffice for every decimal grid](research/decimal-grids.pdf)** gives a working proof for **every positive integer k**. On the 10ᵏ × 10ᵏ⁺¹ rectangle, the smallest possible worst step changes **exactly two sites**. The result includes ten googols at k = 50. The new layouts rearrange the ranks. The observatory keeps the original artwork’s ordering.

The [eight-page paper](research/decimal-grids.pdf) brings the cases together. Seven cyclic shifts handle k = 2. For k = 5 the two lists can stop after 12 low bits agree, leaving room for one high bit to change at the join. These were the two cases left open in [Note 06](research/strip-grid.pdf). Independent review and a detailed comparison with prior mesh results are pending.

| Grid | Edges changing one site | Edges changing two sites |
| --- | ---: | ---: |
| 100 × 1,000 | 101,348 | 97,552 |
| 100,000 × 1,000,000 | 165,857,873,199 | 34,141,026,801 |

These counts describe the particular layouts in Note 07. The theorem optimizes the maximum edge cost. [LaTeX source](research/decimal-grids.tex)

### Try a step and reproduce the checks

Use [strip_grid.py](research/strip_grid.py) with Python 3.10 or later. For k = 1, 3 and 4 keep [direct_grid.py](research/direct_grid.py) in the same directory. Run the following from the repository root.

```bash
python3 research/strip_grid.py 2 step 16 992
python3 research/strip_grid.py 5 info
python3 research/strip_grid.py 50 info
python3 research/check_decimal.py
python3 research/check_strips.py
```

At (16, 992) the rank is 99,648. Moving left changes sites 9 and 10. Moving down changes sites 2 and 5. The [new checks](research/check_decimal.py) visit every cell at k = 2 and count the edges at k = 5 by periodicity. The [earlier checks](research/check_strips.py) verify the reversals, small chain constructions and sample queries through k = 250.

For a second count at k = 5, [audit_five.cpp](research/audit_five.cpp) visits all 3,125,000,000 blocks of 32 cells using the individual bit updates. It needs a C++20 compiler and about 200 MiB of memory.

```bash
g++ -O3 -std=c++20 research/audit_five.cpp -o audit_five
./audit_five
```

The [Note 06 source](research/strip-grid.tex) includes the earlier full-reversal construction and a bound on how rarely two sites change at k = 50.

### The earlier test for general rectangles

**[One change or two?](research/rectangle-family.pdf)** starts with a 3 × 3 example. For any rectangle with at least two cells, a single change per edge is possible exactly when at least one side is a power of two. The note gives a sufficient test for two changes on a wider family. For rectangles of size 10ᵏ × 10ᵏ⁺¹ that earlier test covers a set of exponents of natural density log₂(5/3), about 73.70%. The [proof source](research/rectangle-family.tex) includes the comparison with prior work.

Try the [family algorithm](research/rectangle_family.py) alongside [direct_grid.py](research/direct_grid.py) using Python 3.10 or later. The first two queries are inverses. The [test suite](research/check_family.py) also reproduces the count of 7,360 passing exponents from 13 through 10,000.

```bash
python3 research/rectangle_family.py 2719 1536 encode 17 5
python3 research/rectangle_family.py 2719 1536 decode 2095637
python3 research/check_family.py
```

### The original ten-googol question

**[Two changes suffice](research/two-changes.pdf)** presents a proposed proof that the optimal maximum is **two**. It groups long and short chains into blocks and gives a cyclic Gray ordering that assigns the required numbers to each group. The proof also gives a layout in which fewer than one edge in a trillion costs two bits, and shows that every optimal layout must have at least 176 two-bit edges.

### Try the full two-change layout

[Direct access to ten googols](research/direct-grid.pdf) gives a way to compute any cell or rank without storing the permutation tables. It specializes the tile construction on page 6 of Note 03. Download [direct_grid.py](research/direct_grid.py) or run the following from the repository root with Python 3.10 or later. All three commands work offline with the standard library.

```bash
python3 research/direct_grid.py step 2251799813685248 549755813887
python3 research/direct_grid.py encode 5 1
python3 research/direct_grid.py decode 0
```

The first command lists the four neighbours and the sites that change. Moving down to row **549755813888** flips only sites **205 and 206**. Site zero is the least significant bit. The other commands convert zero-based coordinates to a rank and a rank to coordinates.

### Check the argument

The [proof source](research/two-changes.tex) and [direct-access supplement](research/direct-grid.tex) await independent review. The [original companion](research/two_changes.py) tests the general routing method. The [audit](research/audit_grid.py) separately reconstructs the chain counts, tests the explicit schedule on two complete grids and probes the full layout. Page 5 of Note 04 describes the checks and their limits.

```bash
python3 research/two_changes.py
python3 research/audit_grid.py
```

### Earlier layouts with random access

[The ten-googol grid](research/ten-googols.pdf) rules out one change and gives a reversible arrangement that guarantees at most three. It also shows why a particular family of arrangements cannot reach two. The new construction uses different chains. These experiments leave the original artwork and viewer unchanged.

Read the [LaTeX source](research/ten-googols.tex) or run the [Python implementation](research/ten_googols.py) with Python 3.10 or later. The two sample cells differ at exactly three sites, numbered 0, 166 and 167 from the least significant bit.

```bash
python3 research/ten_googols.py check
python3 research/ten_googols.py encode 5 1
python3 research/ten_googols.py encode 5 2
python3 research/ten_googols.py decode 0
```

### How often does a second hole change?

[One hole at a time](research/folded-grid.pdf) gives a different arrangement. Inside each tile every step changes one bit. Reversing the local order in alternating tiles keeps the local bits fixed when a step crosses a tile boundary. Counting all such boundaries bounds the fraction of steps changing more than one bit by **less than 3 / 2⁵²**. The maximum is still three.

The [proof source](research/folded-grid.tex) and [reversible implementation](research/folded_grid.py) use the first note's chain construction. The third note strengthens the earlier lower bound of 157 two-bit edges to 176. To check the arithmetic, test the inverse and reproduce the three-bit example, run

```bash
python3 research/folded_grid.py check
python3 research/folded_grid.py encode 5629499534213120 4503599627370495
python3 research/folded_grid.py encode 5629499534213120 4503599627370496
```

## Run the viewer

```bash
git clone https://github.com/Cybersytener8/A-Googol-of-Glyphs.git
cd A-Googol-of-Glyphs
```

Open [index.html](index.html) in a modern browser with JavaScript BigInt support. It runs offline. Pick a rank with **Jump to Rank**, sample a region with the root map, or export a single cutout as an SVG plate. Random sampling permits repeats. Keeping the rank lets you return to the exact figure.

## Verify the paper

From the repository root, run these commands with Node.js. None requires external packages.

```bash
node test.js index.html
node verify-v4.js --v5
node verify-v5.js
```

The [original suite](test.js) checks geometry, symmetry and indexing against the actual browser code. The [v4 checks](verify-v4.js) compare the printed coordinates, edge lengths, figure data and example ranks with that implementation. They cross-check the area distribution against an independent digit sum and exhaustively inspect all neighbouring cells at depths 1, 2 and 3. The proof on page 4 handles every positive depth. The [v5 checks](verify-v5.js) independently build three grids, count horizontal and vertical changes, and verify all 50 possible lengths of a decimal carry in the full artwork.

To regenerate the [vector plot data](docs/plots-v4.tex) and rebuild the paper, use Node.js and a TeX installation with pdfLaTeX, Latin Modern, TikZ, microtype, fancyhdr and the standard AMS packages.

```bash
node verify-v4.js --v5 --write
pdflatex -halt-on-error googol-of-glyphs-v5.tex
pdflatex -halt-on-error googol-of-glyphs-v5.tex
```

The [earlier illustration](figure1.png) can be rebuilt with [generate_figure.py](generate_figure.py) using NumPy and Matplotlib.

## Editions and citation

**[Manuscript v5](googol-of-glyphs-v5.pdf)** is a working paper awaiting independent review. Cite it by title, author, revision and the Git commit you consulted. Its appendix describes the checks and AI assistance. The exact claims concern ideal geometry. Two distinct figures can look identical at screen resolution.

The [previous working paper (v4)](googol-of-glyphs-v4.pdf) and its [source](googol-of-glyphs-v4.tex) remain available. Version 5 adds two pages on changes between neighbours and the shortest sequence of valid edits.

The [Zenodo DOI](https://doi.org/10.5281/zenodo.25368998) identifies **software release v1.0.0**, which includes [manuscript v3](googol-of-glyphs-v3.pdf). The [release](https://github.com/Cybersytener8/A-Googol-of-Glyphs/releases/tag/v1.0.0), [v3 source](googol-of-glyphs-v3.tex) and [earlier text](docs/manuscript.md) remain available for comparison.

> Yakunin, M. (2026). *A Googol of Glyphs: A Finite Procedural Artwork Beyond Its Display* (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25368998

[Citation metadata for the software](CITATION.cff) · [All archived versions](https://doi.org/10.5281/zenodo.25368997)

**Copyright © 2026 Mykyta Yakunin. All rights reserved.** See [COPYRIGHT.md](COPYRIGHT.md).
