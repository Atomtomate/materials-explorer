'use strict';
// Preserve display measurements on the native plates. The offline checks
// independently measure the same patches on the shipped, compressed images.
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {make,gates}=require('./sizes.cjs');
const {views,tests}=require('./data.js');
const {address}=require('./pack.cjs');
const {hash}=require('./source.cjs');
const folder=path.join(__dirname,'evidence');
const file=path.join(folder,'scales.json');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const round=x=>+x.toFixed(2);
const [mode,...picked]=process.argv.slice(2);
assert([undefined,'--inspect','--publish'].includes(mode));
assert(!picked.length||mode==='--inspect');
const records=tests.find(t=>t.id==='result').records.filter(r=>r.view!=='under');
const all=records.flatMap(r=>[r.left,r.right]);
const ids=picked.length?picked:all;

async function readSizes(stem,useRaw){
  const key=stem.split('-').at(-2);
  assert(Object.hasOwn(views,key));
  const result={};
  for(const w of [0,...gates[key][1]]){
    const {stats,pixels}=await make(stem,key,w,useRaw);
    assert.equal(pixels.info.width,w||views[key][1]);
    assert(Object.keys(stats).length&&Object.values(stats).every(Number.isFinite));
    result[pixels.info.width]=stats;
  }
  return result;
}

function difference(native,compact){
  const largest={};
  assert.deepEqual(Object.keys(native),Object.keys(compact));
  for(const size of Object.keys(native)){
    const start=native[size],end=compact[size];
    assert.deepEqual(Object.keys(start),Object.keys(end));
    for(const key of Object.keys(start)){
      const error=round(Math.abs(start[key]-end[key]));
      if(!largest[key]||largest[key].error<error)largest[key]={error,width:+size};
    }
  }
  return largest;
}

async function main(){
  const book=mode==='--inspect'?null:read(path.join(folder,'measurements.json')).plates;
  const table=mode?{}:read(file);
  const deltas={};
  if(!mode)assert.deepEqual(Object.keys(table),ids);
  for(const stem of ids){
    const {png,file:webp}=address(stem);
    if(book)assert.equal(hash(fs.readFileSync(webp)),book[stem].webpSHA256);
    if(mode){
      const pngSHA256=hash(fs.readFileSync(png));
      if(book)assert.equal(pngSHA256,book[stem].pngSHA256);
      table[stem]={pngSHA256,levels:await readSizes(stem,true)};
    }
    const {pngSHA256,levels}=table[stem];
    if(book)assert.equal(pngSHA256,book[stem].pngSHA256);
    const compact=await readSizes(stem,false);
    const diff=difference(levels,compact);
    for(const [key,item] of Object.entries(diff)){
      if(!deltas[key]||deltas[key].error<item.error)deltas[key]={stem,...item};
    }
    if(mode==='--inspect')console.log(stem,JSON.stringify(levels));
  }
  if(mode==='--publish'){
    // Refuse to replace an older measurement even if encoders have changed.
    const bytes=JSON.stringify(table,null,2)+'\n';
    if(fs.existsSync(file))assert.equal(fs.readFileSync(file,'utf8'),bytes);
    else fs.writeFileSync(file,bytes,{flag:'wx'});
  }
  console.log(ids.length,'views. Largest absolute changes after WebP at equal sizes');
  console.table(deltas);
}
main().catch(e=>{console.error(e);process.exitCode=1;});
