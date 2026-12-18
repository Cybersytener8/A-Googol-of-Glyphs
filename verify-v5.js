// Exact local statistics for manuscript v5. Run from the repository root.
// Counts derived from residues are compared with independent grid traversals.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('index.html','utf8');
const code = source.split('<script>')[1].split('// 3. APPLICATION STATE')[0].replace(/\(\(\) => \{/, '');
const {D, N, rankToBase100Coords, sumOnesRange, popcountBigInt} =
  vm.runInNewContext(code + '\n;({D,N,rankToBase100Coords,sumOnesRange,popcountBigInt})');

function changes(r, s) {
  return popcountBigInt(r ^ s);
}
function smallChanges(period, step) {
  const out = [0,0,0];
  for (let r = 0; r < period; r++) {
    if (Math.floor(r/step)%10 === 9) continue;
    const bits = changes(BigInt(r),BigInt(r+step));
    if (bits<=2) out[bits]++;
  }
  return out.slice(1);
}
assert.deepEqual(smallChanges(20,1), [10,4]);
assert.deepEqual(smallChanges(400,10), [0,92]);
assert.deepEqual(smallChanges(100,10), [0,24]);
assert.equal(N%400n,0n);

const coords = r => {
  const {iStr,jStr}=rankToBase100Coords(r);
  return [BigInt(iStr),BigInt(jStr)];
};
// Compute carry steps from the interleaved rank itself, independently
// of the formula in the text. Test each possible length of decimal carry.
for (let t=0;t<D;t++) {
  const pattern=BigInt('0'+'09'.repeat(t));
  const power=100n**BigInt(t);
  const delta=(10n*power+1n)/11n;
  assert.equal(power-pattern,delta);
  assert.deepEqual(coords(pattern),[10n**BigInt(t)-1n,0n]);
  assert.deepEqual(coords(power),[10n**BigInt(t),0n]);
  assert.deepEqual(coords(pattern*10n),[0n,10n**BigInt(t)-1n]);
  assert.deepEqual(coords(power*10n),[0n,10n**BigInt(t)]);
  if (t>0) {
    assert.equal(delta%24n,19n);
    assert.equal((5n*delta)%24n,23n);
    assert.ok(changes(pattern,power)>=3 && changes(10n*pattern,10n*power)>=3);
  }
}
for (let k=1n;k<333n;k++) for (const sign of [-1n,1n]) {
  const residue=((1n<<k)+sign)%24n;
  assert.ok(residue!==19n && residue!==23n);
}

// Build depth d recursively by filling the grid in 10 by 10 blocks.
// Count *all* side contacts. No formula for the rank increment is used.
function inspect(d) {
  const side=10**d, n=side**2, grid=new Uint32Array(n);
  function fill(x,y,size,r) {
    if (size===1) { grid[x+side*y]=r; return; }
    const unit=size/10;
    for (let j=0;j<10;j++) for (let i=0;i<10;i++)
      fill(x+i*unit,y+j*unit,unit,100*r+10*j+i);
  }
  fill(0,0,side,0);
  const hist=[Array(33).fill(0),Array(33).fill(0)];
  function add(a,b,axis) {
    let mask=a^b, distance=0;
    while (mask) { mask &= mask-1; distance++; }
    hist[axis][distance]++;
  }
  for (let j=0;j<side;j++) for (let i=0;i<side;i++) {
    const idx=i+side*j;
    if(i+1<side) add(grid[idx],grid[idx+1],0);
    if(j+1<side) add(grid[idx],grid[idx+side],1);
  }
  for (const list of hist) assert.equal(list.reduce((a,b)=>a+b),side*(side-1));
  const counts=hist.flatMap(list=>list.slice(1,3));
  assert.deepEqual(counts,[n/2,n/5,0,d===1?24:23*n/100]);
  console.log('Depth',d,'H1 H2 V1 V2',counts.join(' '));
}
for (const d of [1,2,3]) inspect(d);

// Orient each valid one-site edit toward its lower rank and count once.
for (const n of [1n,13n,100n,257n]) {
  let edits=0n;
  for (let r=0n;r<n;r++) for (let s=0n;s<r;s++)
    if(changes(r,s)===1) edits++;
  assert.equal(edits,sumOnesRange(0n,n));
}
const M=10n**BigInt(D);
assert.equal(M*M,N);
const pairs=sumOnesRange(0n,N);
const scaled=(a,b)=>Number(a*10n**12n/b)/1e12;
const share=scaled(93n*N,200n*M*(M-1n));
const valid=scaled(2n*pairs,N);
const local=scaled(50n*N,pairs);
assert.equal(valid.toFixed(5),'331.85689');
assert.equal(local.toFixed(5),'0.30133');
assert.equal((share*100).toFixed(4),'46.5000');
console.log('Mean legal edits',valid,'adjacent single-edit pairs (%)',local,'at most two changes (%)',share*100);
console.log('Verified decimal carries, residue counts, finite-grid correction and edit graph.');

// Breadth-first distances in truncated cubes versus the number of differing bits.
for (const n of [5,13,64,100,128,137]) {
  for (let start=0;start<n;start++) {
    const dist=Array(n).fill(-1), queue=[start];
    dist[start]=0;
    for (const r of queue) {
      for (let bit=1;bit<n;bit*=2) {
        const s=r^bit;
        if (s<n && dist[s]===-1) {
          dist[s]=dist[r]+1;
          queue.push(s);
        }
      }
    }
    dist.forEach((v,i)=>assert.equal(v,changes(BigInt(i),BigInt(start))));
  }
}
console.log('Verified shortest legal edits by independent breadth-first searches.');
