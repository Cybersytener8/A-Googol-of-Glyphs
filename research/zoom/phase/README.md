# Seven additive levels can force eight Gray changes

[Six-page proof](gray-phase.pdf) · [TeX](gray-phase.tex) · [Previous result](../depth9/) · [Research guide](../)

Number the blocks by a sum of row and column contributions. Within them preserve every decimal zoom interval. Optimise the largest change between side neighbours over all common nonnegative offsets before Gray encoding. With seven levels above the blocks and five free levels within them the exact optimum is **eight**. This gives a counterexample to extrapolating six from zero, one and two free levels.

At depth 12 the grid has side 10¹² and block side 100,000. For every admissible layout some single offset forces at least 62,500,000,000 edges to cost eight or more. The proof gives infinitely many scales. The bound does not settle arbitrary layouts or a prescribed offset.

## Reproduce

Use Python 3.10 or later with assertions enabled, and a C++17 compiler supporting 128-bit integers. Run from this directory.

```sh
c++ -O3 -std=c++17 exclude.cpp -o /tmp/gray-phase-check
python3 -B pool.py | /tmp/gray-phase-check | diff - excluded.txt
python3 -B independent.py | diff - independent.txt
python3 -B verify.py | diff - verified.txt
python3 -B ../shift/certificate.py | diff - ../shift/certificate.txt
python3 -B test.py | diff - tested.txt
```

- [pool.py](pool.py) and [exclude.cpp](exclude.cpp) exclude every digit schedule throughout the stated window. [Output](excluded.txt). Zero in an endpoint column means that axis survived.
- [independent.py](independent.py) implements a second enumeration for the first scale. [Output](independent.txt).
- [verify.py](verify.py) checks all 827 rules in [trees.txt](trees.txt) and the two endpoint inequalities for all 155 step magnitudes. [Output](verified.txt). The inner construction uses the [shift lemma](../shift/) and [window induction](../eight/).
- [test.py](test.py) tests the offset argument on small gaps and the [reader](reader.py) on selected cell pairs. [Output](tested.txt). These sample queries supplement the proof.

```python
from reader import encode, decode

t = 47573952694453306624
a, b = encode(999999, 0, t), encode(1000000, 0, t)
assert (a ^ b).bit_count() == 8
assert decode(a, t) == (999999, 0)
```

Working draft for Mykyta Yakunin. All rights reserved.
