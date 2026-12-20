'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/glyph-storage.html','utf8');
const codec=src.split('<script id="codec">')[1].split('</script>')[0];
const ui=src.split('<script>')[1].split('</script>')[0];
const env={Uint8Array,TextEncoder,TextDecoder};
vm.createContext(env);
vm.runInContext(codec+'\nthis.api={encodeBytes,decodeBytes,importSVG,exportSVG,encodeChunk,decodeChunk}',env);
const {encodeBytes,decodeBytes,importSVG,exportSVG,encodeChunk,decodeChunk}=env.api;
function round(bytes){
 const ns=encodeBytes(bytes);
 for(const n of ns)assert(n<10n**100n);
 const svg=exportSVG(ns);
 assert.deepEqual(decodeBytes(importSVG(svg)).bytes,bytes);
 assert.throws(()=>importSVG(svg+' ' +'<other/>'));
}
for(let len=0;len<=40;len++)round(new Uint8Array(len));
for(let len of [1,2,39,40,41,42,79,80,81,3999,4000]){
 round(new Uint8Array(len).fill(255));
 round(Uint8Array.from({length:len},(_,i)=>i&255))
}
round(new TextEncoder().encode('Привет из Тронхейма! 🐻 Україна 日本'));
assert.throws(()=>encodeBytes(new Uint8Array(4001)));
assert.throws(()=>decodeBytes(encodeBytes(new Uint8Array(81)).slice(0,2)));
const bytes=Uint8Array.from({length:40},(_,i)=>5*i);
const w=encodeChunk(bytes,false);
for(let i=0;i<333;i++){
 const n=w^(1n<<BigInt(i));
 assert.deepEqual(decodeBytes(importSVG(exportSVG([n]))).bytes,bytes);
 for(let j=i+1;j<333;j++)assert.throws(()=>decodeChunk(n^(1n<<BigInt(j))));
}
console.log('All 333 single errors corrected, all 55278 pairs rejected on one full word.');
const nodes={text:{value:'Привет из Тронхейма!'}};
env.document={getElementById:id=>nodes[id]??={}};
vm.runInContext(ui,env);
assert.equal(nodes.result.textContent,nodes.text.value);
nodes.one.onclick();assert.equal(nodes.result.textContent,nodes.text.value);
nodes.two.onclick();assert(nodes.saveData.disabled);
nodes.reset.onclick();assert(!nodes.saveData.disabled);
nodes.text.value='a'.repeat(41);nodes.send.onclick();nodes.next.onclick();
assert.equal(nodes.pos.textContent,'Фигура 2 из 2');
assert.equal(nodes.result.textContent,nodes.text.value);
console.log('Byte, UTF-8, SVG and UI state tests passed.');
