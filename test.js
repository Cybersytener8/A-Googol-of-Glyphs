#!/usr/bin/env node
/**
 * Verification & Regression Test Suite (v3) for:
 * "A Googol of Glyphs: A Finite Procedural Artwork Beyond Its Display"
 *
 * Run:
 *   node test.js
 *   node test.js index.html   (optional: checks HTML/PDF geometry sync)
 */

'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');

// ============================================================================
// 1. Canonical Specification (must match PDF manuscript & observatory exactly)
// ============================================================================

const D = 50;
const M = 10n ** BigInt(D);          // 10^50
const N = M * M;                     // 10^100
const Q = N.toString(2).length;      // ceil(log2(10^100)) = 333

const SCALE = 1000;
const HOLE_X0 = 453;                 // 453 breaks vertical reflection symmetry (452 does NOT)
const HOLE_DX = 12;
const HOLE_Y0 = 275;
const HOLE_DY = 10;
const HOLE_COLS = 9;
const HOLE_RADIUS = 4;               // 4 / 1000

const SHAFT_BOX = { xMin: 427, xMax: 573, yMin: 270, yMax: 640 };

// 34 vertices of closed simple polygon P in clockwise screen coordinates (scaled by 1000)
const POLYGON = [
  [500, 100], [550, 109], [585, 137], [605, 176], [607, 220], [590, 253],
  [573, 270], [573, 640], [626, 610], [683, 620], [723, 654], [741, 702],
  [734, 752], [707, 789], [659, 812], [609, 805], [559, 784], [500, 762],
  [441, 784], [391, 805], [341, 812], [293, 789], [266, 752], [259, 702],
  [277, 654], [317, 620], [374, 610], [427, 640], [427, 270], [410, 253],
  [393, 220], [395, 176], [415, 137], [450, 109],
];

// ============================================================================
// 2. Core Mathematical Primitives
// ============================================================================

function diskCenter(b) {
  assert.ok(Number.isInteger(b) && b >= 0 && b < Q, `bit index out of range: ${b}`);
  return [
    HOLE_X0 + HOLE_DX * (b % HOLE_COLS),
    HOLE_Y0 + HOLE_DY * Math.floor(b / HOLE_COLS),
  ];
}

function rankToPath(r) {
  assert.ok(r >= 0n && r < N, `rank out of range: ${r}`);
  const s = r.toString().padStart(2 * D, '0');
  const path = new Array(D);
  for (let k = 0; k < D; k++) {
    path[k] = Number(s.slice(2 * k, 2 * k + 2));
  }
  return path;
}

function pathToRank(path) {
  assert.equal(path.length, D, 'path must have length D');
  let r = 0n;
  for (let k = 0; k < D; k++) {
    const a = path[k];
    assert.ok(Number.isInteger(a) && a >= 0 && a < 100, `invalid base-100 digit: ${a}`);
    r = r * 100n + BigInt(a);
  }
  return r;
}

function rankToCell(r) {
  const path = rankToPath(r);
  let iStr = '';
  let jStr = '';
  for (let k = 0; k < D; k++) {
    const a = path[k];
    const y = Math.floor(a / 10);
    const x = a % 10;
    iStr += String(x);
    jStr += String(y);
  }
  return { i: BigInt(iStr), j: BigInt(jStr) };
}

function cellToRank(i, j) {
  assert.ok(i >= 0n && i < M && j >= 0n && j < M, 'cell coordinates out of range');
  const iStr = i.toString().padStart(D, '0');
  const jStr = j.toString().padStart(D, '0');
  let rStr = '';
  for (let k = 0; k < D; k++) {
    rStr += jStr[k] + iStr[k];
  }
  return BigInt(rStr);
}

function prefixInterval(prefixDigits) {
  const k = prefixDigits.length;
  assert.ok(k >= 0 && k <= D, 'invalid prefix length');
  let p = 0n;
  for (const a of prefixDigits) {
    assert.ok(Number.isInteger(a) && a >= 0 && a < 100);
    p = p * 100n + BigInt(a);
  }
  const span = 100n ** BigInt(D - k);
  return { L: p * span, U: (p + 1n) * span, count: span };
}

// F_b(n) via division/modulo
function bitCountBefore(n, b) {
  const hb = 1n << BigInt(b);
  const period = hb << 1n;
  const full = (n / period) * hb;
  const rem = n % period;
  return full + (rem > hb ? rem - hb : 0n);
}

// F_b(n) via power-of-two bit-shifts & masks (strictly O(d) bit ops)
function bitCountBeforeShift(n, b) {
  const hb = 1n << BigInt(b);
  const mask = (hb << 1n) - 1n;
  const rem = n & mask;
  return ((n >> BigInt(b + 1)) << BigInt(b)) + (rem > hb ? rem - hb : 0n);
}

function totalOnesBefore(n) {
  let sum = 0n;
  for (let b = 0; b < Q; b++) {
    sum += bitCountBeforeShift(n, b);
  }
  return sum;
}

function totalOnesInInterval(L, U) {
  assert.ok(L >= 0n && L <= U && U <= N);
  return totalOnesBefore(U) - totalOnesBefore(L);
}

function popcountBigInt(x) {
  let c = 0n;
  let v = x;
  while (v > 0n) {
    c += v & 1n;
    v >>= 1n;
  }
  return c;
}

function holeSet(r, x0 = HOLE_X0) {
  const holes = [];
  for (let b = 0; b < Q; b++) {
    if (((r >> BigInt(b)) & 1n) === 1n) {
      holes.push([
        x0 + HOLE_DX * (b % HOLE_COLS),
        HOLE_Y0 + HOLE_DY * Math.floor(b / HOLE_COLS),
      ]);
    }
  }
  return holes;
}

function reflectPoint([x, y]) {
  return [SCALE - x, y];
}

function canonicalPointSetKey(pts) {
  return pts
    .map(([x, y]) => `${x},${y}`)
    .sort()
    .join(';');
}

// ============================================================================
// 3. Geometry Helpers
// ============================================================================

function cross(o, a, b) {
  return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
}

function onSegment(p, a, b) {
  return (
    Math.min(a[0], b[0]) <= p[0] && p[0] <= Math.max(a[0], b[0]) &&
    Math.min(a[1], b[1]) <= p[1] && p[1] <= Math.max(a[1], b[1])
  );
}

function segmentsIntersect(a1, a2, b1, b2) {
  const d1 = cross(a1, a2, b1);
  const d2 = cross(a1, a2, b2);
  const d3 = cross(b1, b2, a1);
  const d4 = cross(b1, b2, a2);
  if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
      ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0))) {
    return true;
  }
  if (d1 === 0 && onSegment(b1, a1, a2)) return true;
  if (d2 === 0 && onSegment(b2, a1, a2)) return true;
  if (d3 === 0 && onSegment(a1, b1, b2)) return true;
  if (d4 === 0 && onSegment(a2, b1, b2)) return true;
  return false;
}

function sqDist(a, b) {
  const dx = a[0] - b[0];
  const dy = a[1] - b[1];
  return dx * dx + dy * dy;
}

function ptSegDist(p, a, b) {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const len2 = dx * dx + dy * dy;
  if (len2 === 0) return Math.hypot(p[0] - a[0], p[1] - a[1]);
  const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / len2));
  return Math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy));
}

function segIntersectsOpenRect(a, b, box) {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  let t0 = 0;
  let t1 = 1;
  const tests = [
    [-dx, a[0] - box.xMin],
    [dx, box.xMax - a[0]],
    [-dy, a[1] - box.yMin],
    [dy, box.yMax - a[1]],
  ];
  for (const [p, q] of tests) {
    if (p === 0) {
      if (q <= 0) return false;
    } else {
      const r = q / p;
      if (p < 0) {
        if (r > t1) return false;
        if (r > t0) t0 = r;
      } else {
        if (r < t0) return false;
        if (r < t1) t1 = r;
      }
    }
  }
  return t0 < t1;
}

function pointStrictlyInsidePolygon(pt, poly) {
  const [px, py] = pt;
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if (cross(poly[j], poly[i], pt) === 0 && onSegment(pt, poly[j], poly[i])) {
      return false;
    }
    const intersects = ((yi > py) !== (yj > py)) &&
      (px < ((xj - xi) * (py - yi)) / (yj - yi) + xi);
    if (intersects) inside = !inside;
  }
  return inside;
}

function twicePolygonArea(poly) {
  let sum = 0;
  for (let i = 0; i < poly.length; i++) {
    const [x1, y1] = poly[i];
    const [x2, y2] = poly[(i + 1) % poly.length];
    sum += x1 * y2 - x2 * y1;
  }
  return Math.abs(sum);
}

// ============================================================================
// 4. Test Runner
// ============================================================================

const tests = [];
function test(name, fn) {
  tests.push({ name, fn });
}

test('1. Parameters: M = 10^50, N = 10^100, q = 333', () => {
  assert.equal(M.toString().length, 51);
  assert.equal(N.toString().length, 101);
  assert.equal(Q, 333);
  assert.ok((1n << BigInt(Q - 1)) < N && N < (1n << BigInt(Q)));
  assert.equal(POLYGON.length, 34);
});

test('2. Polygon simplicity, non-collinearity, bounds inside (0,1)^2, and area 159239/10^6', () => {
  const n = POLYGON.length;
  for (let i = 0; i < n; i++) {
    const [x, y] = POLYGON[i];
    assert.ok(x > 0 && x < SCALE && y > 0 && y < SCALE, `vertex outside (0,1)^2: ${x},${y}`);
    const prev = POLYGON[(i - 1 + n) % n];
    const next = POLYGON[(i + 1) % n];
    assert.notEqual(cross(prev, POLYGON[i], next), 0, `collinear vertex at index ${i}`);
  }
  for (let i = 0; i < n; i++) {
    const a1 = POLYGON[i];
    const a2 = POLYGON[(i + 1) % n];
    assert.ok(sqDist(a1, a2) > 0, `zero-length edge at ${i}`);
    for (let j = i + 1; j < n; j++) {
      if (j === i + 1 || (i === 0 && j === n - 1)) continue;
      const b1 = POLYGON[j];
      const b2 = POLYGON[(j + 1) % n];
      assert.equal(
        segmentsIntersect(a1, a2, b1, b2),
        false,
        `self-intersection between edge ${i} and edge ${j}`
      );
    }
  }
  assert.equal(twicePolygonArea(POLYGON), 318478);
});

test('3. Symmetry group Sym(P) = {Id, R} via unique edge-length profiles & cyclic reversal', () => {
  const n = POLYGON.length;
  const profiles = POLYGON.map((v, i) => {
    const prev = POLYGON[(i - 1 + n) % n];
    const next = POLYGON[(i + 1) % n];
    const d1 = sqDist(v, prev);
    const d2 = sqDist(v, next);
    return { index: i, v, pair: [Math.min(d1, d2), Math.max(d1, d2)] };
  });

  const topMatches = profiles.filter((p) => p.pair[0] === 2581 && p.pair[1] === 2581);
  assert.equal(topMatches.length, 1);
  assert.deepEqual(topMatches[0].v, [500, 100]);

  const botMatches = profiles.filter((p) => p.pair[0] === 3965 && p.pair[1] === 3965);
  assert.equal(botMatches.length, 1);
  assert.deepEqual(botMatches[0].v, [500, 762]);

  for (let i = 0; i < n; i++) {
    const revIdx = (n - i) % n;
    assert.deepEqual(reflectPoint(POLYGON[i]), POLYGON[revIdx]);
  }
});

test('4. Open shaft containment, disk separation, and true boundary clearance 20/1000', () => {
  assert.equal(pointStrictlyInsidePolygon([500, 455], POLYGON), true);
  const n = POLYGON.length;
  for (let i = 0; i < n; i++) {
    assert.equal(
      segIntersectsOpenRect(POLYGON[i], POLYGON[(i + 1) % n], SHAFT_BOX),
      false,
      `edge ${i} enters open shaft box`
    );
  }

  const centers = [];
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  let minBdryDist = Infinity;

  for (let b = 0; b < Q; b++) {
    const [cx, cy] = diskCenter(b);
    centers.push([cx, cy]);
    minX = Math.min(minX, cx - HOLE_RADIUS);
    maxX = Math.max(maxX, cx + HOLE_RADIUS);
    minY = Math.min(minY, cy - HOLE_RADIUS);
    maxY = Math.max(maxY, cy + HOLE_RADIUS);

    assert.ok(cx - HOLE_RADIUS > SHAFT_BOX.xMin);
    assert.ok(cx + HOLE_RADIUS < SHAFT_BOX.xMax);
    assert.ok(cy - HOLE_RADIUS > SHAFT_BOX.yMin);
    assert.ok(cy + HOLE_RADIUS < SHAFT_BOX.yMax);
    assert.equal(pointStrictlyInsidePolygon([cx, cy], POLYGON), true);

    for (let i = 0; i < n; i++) {
      const d = ptSegDist([cx, cy], POLYGON[i], POLYGON[(i + 1) % n]);
      if (d < minBdryDist) minBdryDist = d;
    }
  }

  assert.deepEqual([minX, maxX, minY, maxY], [449, 553, 271, 639]);
  assert.ok(Math.abs((minBdryDist - HOLE_RADIUS) - 20) < 1e-12, `unexpected clearance: ${minBdryDist - HOLE_RADIUS}`);

  let minSqDist = Infinity;
  for (let i = 0; i < centers.length; i++) {
    for (let j = i + 1; j < centers.length; j++) {
      const d2 = sqDist(centers[i], centers[j]);
      if (d2 < minSqDist) minSqDist = d2;
    }
  }
  assert.equal(minSqDist, 100);
});

test('5. Reflection incompatibility (9 != 7 mod 12) + S_1 != R(S_256) regression', () => {
  const allowedSet = new Set();
  for (let b = 0; b < Q; b++) {
    const [cx, cy] = diskCenter(b);
    assert.equal(cx % 12, 9);
    allowedSet.add(`${cx},${cy}`);
  }
  for (let b = 0; b < Q; b++) {
    const [rx, ry] = reflectPoint(diskCenter(b));
    assert.equal(((rx % 12) + 12) % 12, 7);
    assert.equal(allowedSet.has(`${rx},${ry}`), false);
  }

  const s1Reflected453 = canonicalPointSetKey(holeSet(1n, 453).map(reflectPoint));
  const s256Direct453 = canonicalPointSetKey(holeSet(256n, 453));
  assert.notEqual(s1Reflected453, s256Direct453);

  const s1Reflected452 = canonicalPointSetKey(holeSet(1n, 452).map(reflectPoint));
  const s256Direct452 = canonicalPointSetKey(holeSet(256n, 452));
  assert.equal(s1Reflected452, s256Direct452);
});

test('6. Boundary addresses, base-100 partition identity, and coordinate round-trip', () => {
  const samples = [
    0n, 1n, 9n, 10n, 99n, 100n, 256n,
    (1n << 332n) - 1n, 1n << 332n, N / 2n, N - 2n, N - 1n,
    1234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890n,
  ];

  for (const r of samples) {
    assert.equal(pathToRank(rankToPath(r)), r);
    const { i, j } = rankToCell(r);
    assert.equal(cellToRank(i, j), r);
  }
  assert.deepEqual(rankToCell(0n), { i: 0n, j: 0n });
  assert.deepEqual(rankToCell(N - 1n), { i: M - 1n, j: M - 1n });

  for (const prefix of [[], [0], [42], [87, 51, 99]]) {
    const parent = prefixInterval(prefix);
    let cursor = parent.L;
    let totalCount = 0n;
    for (let child = 0; child < 100; child++) {
      const iv = prefixInterval([...prefix, child]);
      assert.equal(iv.L, cursor);
      cursor = iv.U;
      totalCount += iv.count;
    }
    assert.equal(cursor, parent.U);
    assert.equal(totalCount, parent.count);
  }
});

test('7. Bit-shift F_b equivalence, brute-force popcount agreement, and root coverage', () => {
  for (const nVal of [0n, 1n, 256n, 10n ** 50n, (1n << 332n) - 1n, 1n << 332n, N - 1n, N]) {
    for (const b of [0, 1, 7, 63, 200, 331, 332]) {
      assert.equal(bitCountBeforeShift(nVal, b), bitCountBefore(nVal, b));
    }
  }

  const intervals = [
    [0n, 1n],
    [0n, 100n],
    [13n, 257n],
    [500n, 2048n],
    [(1n << 100n) - 75n, (1n << 100n) + 75n],
    [(1n << 332n) - 50n, (1n << 332n) + 50n],
    [N - 100n, N],
  ];

  for (const [L, U] of intervals) {
    let brute = 0n;
    for (let r = L; r < U; r++) brute += popcountBigInt(r);
    assert.equal(totalOnesInInterval(L, U), brute);
  }

  const rootBits = totalOnesInInterval(0n, N);
  const meanHoles = Number((rootBits * 10000000000n) / N) / 1e10;
  assert.ok(Math.abs(meanHoles - 165.9284434079) < 1e-7);

  const polyArea = 159239 / 1e6;
  const diskArea = Math.PI * (HOLE_RADIUS / SCALE) ** 2;
  const rhoPct = (polyArea - diskArea * meanHoles) * 100;
  assert.ok(Math.abs(rhoPct - 15.08985267) < 1e-6);
});

test('8. Proposition 2 explicit disk sequence D_k strictly inside asymmetric B((535,455), 30)', () => {
  const bx = 535, by = 455, br = 30;
  // B_bar strictly right of reflection axis x = 500 and strictly inside shaft box
  assert.ok(bx - br > 500 && bx + br < SHAFT_BOX.xMax);
  assert.ok(by - br > SHAFT_BOX.yMin && by + br < SHAFT_BOX.yMax);

  for (let k = 1; k <= 30; k++) {
    const xk = 510 + 48 * 2 ** (-k);
    const rk = 8 * 2 ** (-k);
    const xNext = 510 + 48 * 2 ** (-(k + 1));
    const rNext = 8 * 2 ** (-(k + 1));
    assert.ok((xk - rk) - (xNext + rNext) > 0, `D_${k} overlaps D_${k + 1}`);
    assert.ok(Math.abs(xk - bx) + rk < br, `D_${k} exits disk B`);
  }
});

// Optional HTML sync check: `node test.js index.html`
const htmlPath = process.argv[2];
if (htmlPath) {
  test(`9. HTML/PDF geometry sync check on ${htmlPath}`, () => {
    const src = fs.readFileSync(htmlPath, 'utf8');
    assert.ok(
      /\bHOLE_X0\s*=\s*453\b/.test(src) || /453\s*\+\s*12/.test(src),
      `${htmlPath} does not set canonical offset 453`
    );
    assert.equal(
      /\bHOLE_X0\s*=\s*452\b/.test(src) || /452\s*\+\s*12/.test(src),
      false,
      `${htmlPath} still uses legacy symmetric offset 452 (breaks Theorem 1!)`
    );
    assert.ok(/\[\s*500\s*,\s*100\s*\]/.test(src) && /\[\s*500\s*,\s*762\s*\]/.test(src),
      `${htmlPath} missing canonical apex/notch vertices`);
  });
}

// Execute the exact shipped arithmetic and geometry, not just the reference copy.
if (htmlPath) {
  test('10. Shipped HTML core agrees with independent reference', () => {
    const vm = require('node:vm');
    const src = fs.readFileSync(htmlPath, 'utf8');
    const code = src.split('<script>')[1].split('// 3. APPLICATION STATE')[0]
      .replace(/\(\(\) => \{/, '');
    const actual = vm.runInNewContext(code + '\n;({D,N,Q,CENTERS,POLYGON,Fb,sumOnesRange,rankToBase100Coords})');
    assert.equal(actual.D, D);
    assert.equal(actual.N, N);
    assert.equal(actual.Q, Q);
    assert.equal(JSON.stringify(actual.POLYGON), JSON.stringify(POLYGON));
    for (let b = 0; b < Q; b++) {
      assert.equal(JSON.stringify(actual.CENTERS[b]), JSON.stringify(diskCenter(b)));
      for (const n of [0n, 1n, 256n, 1n<<332n, N-1n, N]) {
        assert.equal(actual.Fb(n,b), bitCountBefore(n,b));
      }
    }
    assert.equal(actual.sumOnesRange(0n,N),totalOnesInInterval(0n,N));
    for (const r of [0n,256n,1n<<332n,N-1n]) {
      const cell=rankToCell(r), coords=actual.rankToBase100Coords(r);
      assert.equal(BigInt(coords.iStr),cell.i);
      assert.equal(BigInt(coords.jStr),cell.j);
    }
  });
}

let passed = 0;
for (const t of tests) {
  try {
    t.fn();
    console.log(`PASS  ${t.name}`);
    passed++;
  } catch (err) {
    console.error(`FAIL  ${t.name}`);
    console.error(err);
    process.exitCode = 1;
  }
}
console.log(`\n${passed}/${tests.length} tests passed.`);

