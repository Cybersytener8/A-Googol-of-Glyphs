# A Googol of Glyphs

### A finite procedural artwork beyond its display

**Mykyta Yakunin · December 2026**

[Archived release v1.0.0 · DOI: 10.5281/zenodo.25368998](https://doi.org/10.5281/zenodo.25368998) · [GitHub release](https://github.com/Cybersytener8/A-Googol-of-Glyphs/releases/tag/v1.0.0)

> Can a finite artwork contain more distinct objects than there are baryons in the observable universe, without requiring a correspondingly large file?

A Googol of Glyphs is an experiment in mathematical art, procedural geometry and descriptive complexity. It defines a single planar artwork containing exactly **10¹⁰⁰ connected components** — one googol of individually addressable, perforated phallic glyphs.

The deliberately absurd motif serves a serious purpose: exploring the difference between a mathematical object, its description, its visualization and its physical realization.

[Explore the source](index.html) · [Read the v3 working manuscript (PDF)](googol-of-glyphs-v3.pdf) · [LaTeX source](googol-of-glyphs-v3.tex)

## The artwork in numbers

| Property | Value |
| --- | ---: |
| Connected components | 10¹⁰⁰ |
| Grid dimensions | 10⁵⁰ × 10⁵⁰ |
| Hierarchical depth | 50 |
| Children per hierarchical tile | 100 |
| Candidate perforations per glyph | 333 |
| Mean perforations per glyph | ≈ 165.9284434 |
| Total ink coverage | ≈ 15.0898527% |
| Estimated baryons in the observable universe | ≈ 8.7 × 10⁷⁹ |

The artwork contains roughly 10²⁰ times as many components as the estimated baryon count of the observable universe. This is an illustrative cosmological comparison, not an exact physical bound.

## Extinction Observatory

The accompanying interactive browser artwork provides a way to inspect selected specimens from this otherwise unrenderable collection.

- Address any glyph by its integer rank, from zero to 10¹⁰⁰ − 1.
- Explore the root-level aggregate coverage map.
- Inspect the binary perforation pattern of an individual specimen.
- Preserve selected specimens in a local vault.
- Export an archival museum plate as SVG.

The observatory samples with replacement using browser cryptographic pseudorandomness; truly independent uniform draws are an idealized model. The observatory is a viewing instrument, not a full raster of the artwork. Its extinction metaphor is an artistic interface layer; it does not alter the underlying mathematical set.

## Mathematical construction

The unit square is recursively divided into 10 × 10 children over 50 levels. Every cell corresponds to a unique base-100 address and contains one scaled copy of a fixed polygon with selected circular holes.

The 333-bit binary representation of rank r determines which candidate holes are removed. Because the holes are disjoint and strictly interior, each glyph remains connected. Because different ranks differ in at least one bit, their normalized local geometries are distinct. The cells separate the components from one another.

The canonical asymmetric hole-grid offset (x₀ = 453/1000) eliminates reflection collisions. The v3 manuscript proves pairwise non-congruence under planar Euclidean isometries and gives explicit symmetry and containment checks.

### Exact aggregate area

A prefix of length k, interpreted as a base-100 integer p, identifies the interval

$$
[L,U)=[p\,100^{50-k},(p+1)\,100^{50-k}).
$$

Let a be the polygon area, c the area of one circular hole, and h = 2ᵇ. The number of ones in bit position b among ranks from zero to n − 1 is

$$
F_b(n)=h\left\lfloor\frac{n}{2h}\right\rfloor+\max(0,n\bmod(2h)-h).
$$

The ink fraction of the corresponding tile is

$$
\rho(L,U)=a-\frac{c}{U-L}\sum_{b=0}^{332}(F_b(U)-F_b(L)).
$$

This requires O(q) arbitrary-precision integer operations for q bit positions, rather than enumeration of the tile's glyphs. Bit complexity is higher than the operation count. Displayed decimal coverage values are rounded.

## Running locally

No installation, build step, server or API key is required.

```bash
git clone https://github.com/Cybersytener8/A-Googol-of-Glyphs.git
cd A-Googol-of-Glyphs
```

Open `index.html` in a modern browser with JavaScript BigInt support. The viewer is self-contained.

## Verification and reproducibility

```bash
node test.js index.html
pdflatex googol-of-glyphs-v3.tex
pdflatex googol-of-glyphs-v3.tex
```

The zero-dependency Node.js suite verifies the polygon geometry, symmetry, disk separation, addresses, exact bit sums, and agreement with the actual shipped HTML core. The checked-in figure can be regenerated using `python3 generate_figure.py` (NumPy and Matplotlib required).

## Repository

| File | Purpose |
| --- | --- |
| [index.html](index.html) | Extinction Observatory — standalone HTML, CSS and JavaScript |
| [googol-of-glyphs-v3.pdf](googol-of-glyphs-v3.pdf) | Current working manuscript (v3), with figures and mathematical proofs |
| [googol-of-glyphs-v3.tex](googol-of-glyphs-v3.tex) | LaTeX source |
| [figure1.png](figure1.png) and [generate_figure.py](generate_figure.py) | Reproducible three-scale illustration |
| [test.js](test.js) | Automated verification and regression checks |
| [CITATION.cff](CITATION.cff) | Citation metadata |
| [COPYRIGHT.md](COPYRIGHT.md) | Copyright and rights notice |
| [docs/manuscript.md](docs/manuscript.md) | Archived earlier manuscript |

## Scope and limitations

- This is a finite construction, not an infinite fractal or a collection of independently randomized images.
- The compact procedural definition does not imply that a fully resolved raster can be stored or displayed at comparable cost.
- No googol-sized physical collection or raster has been produced.
- The project is an expository mathematical-art experiment, not a claim of a new theorem in information theory or cosmology.
- The manuscript remains a working text; author review of the final prose and AI disclosure, independent mathematical review, and a fuller prior-art review are still needed. The DOI identifies the archived software release (which includes the working manuscript), not an independently peer-reviewed article.

## Suggested citation

Yakunin, M. (2026). *A Googol of Glyphs: A Finite Procedural Artwork Beyond Its Display* (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25368998

Version-specific DOI: [10.5281/zenodo.25368998](https://doi.org/10.5281/zenodo.25368998). All-versions DOI: [10.5281/zenodo.25368997](https://doi.org/10.5281/zenodo.25368997).

## Copyright and rights

**Copyright © 2026 Mykyta Yakunin. All rights reserved.** The work is publicly available for reference and citation; no additional permission to reproduce, distribute, adapt, or commercially exploit the author's protected material is granted. Applicable law, platform terms, and any third-party licenses remain unaffected. See [COPYRIGHT.md](COPYRIGHT.md). The Zenodo archive uses an explicit custom All rights reserved designation.

## References

- Ken Perlin, [An Image Synthesizer](https://doi.org/10.1145/325165.325247), 1985.
- Paul M. B. Vitányi, [How Incomputable Is Kolmogorov Complexity?](https://doi.org/10.3390/e22040408), 2020.
- Planck Collaboration, [Planck 2018 Results. VI. Cosmological Parameters](https://doi.org/10.1051/0004-6361/201833910), 2020.

---

*Small as a definition. Vast as an artwork.*

