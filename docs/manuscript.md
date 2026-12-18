A Googol of Glyphs:
A Finite Procedural Artwork Beyond Its Display
Mykyta Yakunin
18 December 2026
Abstract
Can a finite artwork contain more separate objects than there are baryons in the
observable universe, without requiring a correspondingly large file? We construct a
compact planar artwork containing exactly 10100 connected components, each having
a distinct perforated glyph that is pairwise non-congruent to every other component
under all planar isometries. Every component is independently addressable. A base-
100 hierarchy turns a spatial tile into a contiguous interval of integer labels; the area
of that tile follows from a binary digit-sum formula rather than an enumeration of its
contents. A small offline implementation distinguishes mathematical definition, exact
local vector geometry, aggregate display, and full-resolution rasterization. The work is
an expository mathematical-art experiment, not a claim of a new result in information
theory or cosmology.
1 The question
An intentionally absurd starting question motivates a serious distinction: can an artist
make a picture containing a googol of small, individually distinguishable phallic symbols
without actually drawing a googol of marks? Function-defined imagery has a long prece-
dent in procedural graphics, including Perlin’s work on image synthesis [1]. Combinatorial
spaces of images also have a rich lineage in conceptual art and recreational mathematics,
from Jorge Luis Borges’s The Library of Babel [2] and John F. Simon Jr.’s algorithmic artwork
Every Icon [3] to Jeff Tupper’s self-referential formula [4]. Unlike exhaustive pixel-grid enu-
merations—where almost all states are indistinguishable white noise—the present con-
struction guarantees that every single indexed element is a valid, recognizable glyph.
We give a finite construction, not an infinite fractal or a promise to generate more
pictures later. We choose a fixed integer d = 50 and define one compact subset of the
unit square. We then prove its component count and pairwise non-congruence, and give
a random-access method for its local geometry. A second algorithm computes the exact
area of any aligned hierarchical tile. The aesthetic choice of glyph can be replaced without
changing the enumeration.
2 A finite planar artwork
Let M = 10d, N = M 2 = 100d, and q = dlog2 N e = 333. Subdivide [0, 1]2 into M × M equal
square cells with side 1/M . We index the cells hierarchically. At each level, split a parent
square into 10 × 10 children, assigning the child at column x and row y, for 0 ≤ x, y ≤ 9,
the digit a = 10y + x. A path (a1, . . . , ad) labels a unique cell, with rank
r =
d∑
j=1
aj 100d−j , 0 ≤ r < N.
1
Conversely, the base-100 expansion of r, padded to d digits, selects the cell. Let (ir, jr)
be its column and row, obtained by concatenating the units and tens digits of the path,
respectively.
Let P ⊂ (0, 1)2 be the closed simple polygon whose 34 vertices are listed in the ap-
pendix. Its silhouette was chosen for the humorous premise; the proof only needs a topo-
logical disk containing an interior rectangle. Variation across the 10100 motifs is intention-
ally encoded by binary perforations within this fixed outer contour so that connectivity,
absence of self-intersections, and exact tile areas can be established analytically without
numerical approximation.
Place q pairwise disjoint open disks Db of radius 4/1000 at the points
cb = 1
1000
(453 + 12(b mod 9), 275 + 10bb/9c), 0 ≤ b < q.
All disk closures lie inside the rectangle [449, 553] × [271, 639] scaled by 1/1000, which lies
strictly within the interior shaft (427, 573) × (270, 640) of P ; their mutual separation is at
least 2/1000. Write b(r) = br/2bc mod 2. The rank-r glyph is
Sr = P \ ⋃
b(r)=1
Db.
The full artwork is the following single compact planar set:
A =
N −1⋃
r=0
{ (ir, jr) + u
M : u ∈ Sr
}
. (1)
No elements of this union need to be stored separately to specify A.
Theorem 1. The compact set A has exactly 10100 connected components. Moreover, the glyphs
Sr are pairwise non-congruent under the full group of planar isometries E(2).
Proof. Removing finitely many open disks whose closures are pairwise disjoint and strictly
interior to a simple polygonal disk leaves a nonempty path-connected compact set: any
path crossing a removed disk can be detoured along its boundary circle. Thus every Sr
is connected. Each affine image of Sr in (1) lies strictly within its own cell, at a positive
distance from the cell boundary. There are finitely many such compact images; they are
mutually separated, so each constitutes a distinct connected component. The number of
cells is N = 10100.
Now suppose r 6 = s and let T ∈ E(2) be a planar isometry such that T (Sr) = Ss. Since
T must preserve the outer boundary ∂P of the connected component, T must be a sym-
metry of the polygon P . By inspection of the vertex coordinates in the appendix, P is
symmetric only under the vertical reflection R(x, y) = (1 − x, y), so T ∈ {Id, R}.
If T = Id, then Sr = Ss. Because r 6 = s, their q-bit binary expansions differ in some bit
position b, so the center cb belongs to exactly one of Sr or Ss, a contradiction.
If T = R, then R must map the set of removed disks of Sr onto the set of removed disks
of Ss. Since r 6 = s, at least one of them is nonzero and therefore has at least one removed
disk Db with center cb = (xb/1000, yb/1000), where xb = 453 + 12k ≡ 9 (mod 12). Under
reflection, the image center has scaled horizontal coordinate
1000 − xb = 547 − 12k ≡ 7 (mod 12),
which does not equal xb′ for any 0 ≤ b′ < q. Hence R(Db) cannot coincide with any candi-
date disk Db′ , a contradiction. Therefore, Sr and Ss are non-congruent for all r 6 = s.
2
3 Exact area without enumeration
The hierarchy is useful for more than navigation. A path prefix p of length k (interpreted
as a base-100 integer) selects exactly the interval
[L, U ) = [p · 100d−k, (p + 1) · 100d−k).
The number of enclosed glyphs is m = U − L = 100d−k.
Let a = area(P ) = 159239/106 by the shoelace formula and c = π(4/1000)2. Let w(r) =∑q−1
b=0 b(r) be the binary population count of r. Then a glyph has area a − cw(r) in local
coordinates. We can obtain the sum of all hole counts in the tile using one formula per bit
position.
Proposition 1. For integers 0 ≤ L < U ≤ N , set hb = 2b and define
Fb(n) = hb
⌊ n
2hb
⌋
+ max(0, (n mod 2hb) − hb
).
Then the fraction of a depth-k tile occupied by ink is exactly
ρ(L, U ) = a − c
U − L
q−1∑
b=0
(Fb(U ) − Fb(L)). (2)
Proof. Bit b cycles through hb zeros followed by hb ones. Each complete cycle contributes
hb ones and the remaining partial cycle contributes max(0, (n mod 2hb) − hb). Thus Fb(n)
counts the ones in bit b over 0 ≤ r < n. Summing differences over all q bit positions yields∑U −1
r=L w(r). Each glyph occupies its own cell and areas scale uniformly by M −2. Dividing
the summed glyph area by the tile area mM −2 gives (2).
The root of the construction has average hole count approximately 165.9284434 and to-
tal ink coverage approximately 15.0898527%. The numbers are derived from exact integer
sums; only the printed decimal values are rounded. The operation count of the digit-sum
method is O(q) arbitrary-precision integer operations, not O(U − L). Bit complexity is
higher than this count because the integers have up to O(q) bits.
4 Rendering and information
The accompanying viewer stores the current prefix rather than an array of N glyphs. It
uses arbitrary-precision integer arithmetic for the address and the digit sums. At depth
k < 49, it displays the 100 child tiles as a relative false-colour map of their area fractions,
computed from (2). At depth 49, it draws the 100 individual glyphs. At depth 50, it draws
one selected glyph at large scale (any colour shading applied in the viewer is purely visual
styling of the monochrome set A). Direct search by rank bypasses all previous levels, and
the last two views can export SVG polygon and circle paths.
The general family is not limited to a googol. For an arbitrary positive integer d, replace
the fixed grid of 333 candidate holes by a sufficiently fine finite grid inside a fixed interior
rectangle, with radii smaller than half the grid spacing. With the algorithm fixed, a self-
delimiting binary description of d takes O(log d) bits (for d ≥ 2). Hence a canonical finite
encoding of the defined artwork (for example, a list of polygon and circle descriptions in
rank order) admits a description of length O(log d), even though the number of compo-
nents is 100d. This is an upper bound on descriptive complexity in the sense of algorithmic
information theory [5], not a claim that the implementation is an optimal compressor or
that the artwork contains N independently chosen random bits.
3
There is a different lower bound for a resolved, uncompressed display: if every con-
nected component must contain at least one distinct foreground sample, the display needs
at least N foreground samples. A regular square grid that allocates even one raster sam-
ple per cell has side 1050 samples at d = 50; resolving the shape and perforations requires
more. This statement is conditional on a display model; it is not a bound on every possible
physical or symbolic representation of the artwork.
5 The cosmological comparison
A useful scale comparison is the baryon number of the observable universe, not the exact
number of neutral atoms in the entire universe. Using a spatially flat ΛCDM estimate, the
present baryon density is ρb = Ωb · 3H2
0 /(8πG). With Planck values H0 ' 67.4 km s−1 Mpc−1
and Ωbh2 ' 0.0224 [6], where h = 0.674, the density is approximately 4.2 × 10−28 kg m−3.
For a present observable radius of roughly 46 billion light-years [7], and using the proton
mass mp as an approximate mass per baryon [8], the scale is
Nb ≈ 4πR3ρb
3mp
≈ 8.7 × 1079.
Thus 10100/Nb is about 1.1 × 1020. The comparison is an order-of-magnitude calculation
under the stated cosmological model, not a proof of an exact physical upper bound. Most
baryonic matter need not be in neutral atomic form, and the size of the entire universe is
unknown.
The artwork is small as a definition; it is vast as a collection of formally distinct con-
nected components. No astronomically large raster or physical collection has been pro-
duced. This separation between definition, display, and material realization is the point of
the work.
A Reproducible geometry and software
The vertices of P , in clockwise order in the screen coordinate convention (positive y down-
ward), are the following 34 integer pairs divided by 1000:
(500, 100), (550, 109), (585, 137), (605, 176), (607, 220), (590, 253), (573, 270),
(573, 640), (626, 610), (683, 620), (723, 654), (741, 702), (734, 752), (707, 789),
(659, 812), (609, 805), (559, 784), (500, 762), (441, 784), (391, 805), (341, 812),
(293, 789), (266, 752), (259, 702), (277, 654), (317, 620), (374, 610), (427, 640),
(427, 270), (410, 253), (393, 220), (395, 176), (415, 137), (450, 109).
The accompanying source code and interactive viewer (available at [Repository URL])
separate the core arbitrary-precision integer arithmetic and geometry, the browser ren-
derer, the self-contained viewer, and a verification test script. Automated tests verify bound-
ary addresses, the base-100 partition identity, bit-sum differences against direct popula-
tion counts, and the coordinate round-trip.
References
[1] K. Perlin. An image synthesizer. ACM SIGGRAPH Computer Graphics, 19(3):287–296, 1985.
doi:10.1145/325165.325247.
4
[2] J. L. Borges. La biblioteca de Babel (The Library of Babel). In El jardín de senderos que se
bifurcan, Editorial Sur, Buenos Aires, 1941.
[3] J. F. Simon Jr. Every Icon. Algorithmic artwork, 1997.
[4] J. Tupper. Reliable two-dimensional graphing methods for mathematical formulae with
two free variables. In Proceedings of the 28th Annual Conference on Computer Graphics
and Interactive Techniques (SIGGRAPH ’01), pp. 77–86, 2001. doi:10.1145/383259.383267.
[5] P. M. B. Vitányi. How incomputable is Kolmogorov complexity? Entropy, 22(4):408, 2020.
doi:10.3390/e22040408.
[6] Planck Collaboration. Planck 2018 results. VI. Cosmological parameters. Astronomy &
Astrophysics, 641:A6, 2020. doi:10.1051/0004-6361/201833910.
[7] J. R. Gott III, M. Jurić, D. Schlegel, F. Hoyle, M. Vogeley, M. Tegmark, N. Bahcall, and
J. Brinkmann. A map of the universe. The Astrophysical Journal, 624(2):463–484, 2005.
doi:10.1086/428890.
[8] NIST. CODATA value: proton mass. 2022 CODATA Recommended Values, NIST Constants
Database.
5
