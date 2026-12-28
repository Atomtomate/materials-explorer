'use strict';
// Pair old capture pixels with corrected capture pixels before WebP encoding.
// Reject changed cameras, source, shader, exposure, seed or file identity.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {read}=require('../../trial/surfaces.cjs');
const {locations}=require('./assembly.cjs');
const proof=require('./assembly/aligned/sightlines.json');
const old=require('./assembly/meter.json');
const root=path.resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/water');
const archive=path.join(__dirname,'assembly','aligned');
const hash=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const round=(_,v)=>typeof v==='number'?Number(v.toPrecision(7)):v;
const Y=(r,g,b)=>.2126*r+.7152*g+.0722*b;
const tags=['day-both','shelf-both','dawn-both','day-layout'];

async function input(folder,tag){
  const at=ext=>path.join(root,folder,tag+ext);
  const rec=JSON.parse(fs.readFileSync(at('.json'),'utf8'));
  const [x0,y0,x1,y1]=rec.clip,w=x1-x0,h=y1-y0;
  for(const ext of ['.png','.exr'])assert.equal(hash(at(ext)),rec.files[tag+ext]);
  const buf=await sharp(at('.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
  const exr=read(at('.exr'),w,h);
  const raw=Float64Array.from(exr['Linear.R'],(r,i)=>Y(r,exr['Linear.G'][i],exr['Linear.B'][i]));
  const rgb=Float64Array.from(raw,(_,i)=>Y(...buf.subarray(i*3,i*3+3)));
  return {rec,rgb,raw,w,h,x0,y0};
}

async function pair(tag){
  const before=await input('assembly',tag),after=await input('aligned',tag);
  const {rec,w,h,x0,y0}=after;
  assert.deepEqual(old[tag].inputs,before.rec.files);
  assert.equal(hash(path.join(__dirname,'legacy','assembly.py')),before.rec.runner);
  assert.equal(hash(path.join(__dirname,'assembly.py')),rec.runner);
  assert.deepEqual(rec.alignment,proof.shoalAlignment);
  for(const k of ['camera','variant','source','reference','size','device','version','clip','lights',
    'natural','exposure','samples','seed','variantSource','mood','view'])assert.deepEqual(rec[k],before.rec[k],k);
  // These are projected bounding boxes of the impacted vertices at both placements.
  // They deliberately include gaps, but exclude refraction by local wave slopes.
  const boxes=Object.values(proof.shoalAffected_px).flatMap(
    row=>[row[rec.view+'_bad'],row[rec.view+'_correct']]);
  const gap=(x,y)=>Math.min(...boxes.map(([[l,r],[t,b]])=>
    Math.hypot(Math.max(l-x,0,x-r),Math.max(t-y,0,y-b))));
  const diffs={};
  for(const k of ['raw','rgb'])diffs[k]=Float64Array.from(after[k],(v,i)=>Math.abs(v-before[k][i]));
  const stats=(ids)=>{
    assert(ids.length>0);
    const diff=k=>mean(ids.map(i=>diffs[k][i]));
    return {n:ids.length,meanAbsLinearY:diff('raw'),meanAbsDisplayY:diff('rgb'),
      fractionOver4Codes:ids.filter(i=>diffs.rgb[i]>4).length/ids.length};
  };
  const full=[],overlap=[],other=[];
  for(let i=0;i<w*h;i++){
    full.push(i);
    const x=i%w+x0+.5,y=Math.floor(i/w)+y0+.5;
    (gap(x,y)<=1e-6?overlap:other).push(i);
  }
  let minimum=Infinity;
  const rows=locations(rec).map(({marks},j)=>{
    const row={};
    for(const k of ['stone','tile','label']){
      const ids=[];
      for(const m of marks){
        const x=Math.floor(m[k][0]);
        for(let l=-1;l<=1;l++){
          const y=Math.floor(m[k][1])+l;
          minimum=Math.min(minimum,gap(x+.5,y+.5));
          ids.push((y-y0)*w+x-x0);
        }
      }
      const Y8=o=>mean(ids.map(i=>o.rgb[i]));
      const linear=o=>mean(ids.map(i=>o.raw[i]));
      row[k]={...stats(ids),before:Y8(before),after:Y8(after),linearBefore:linear(before),linearAfter:linear(after)};
    }
    const ratio=k=>(row.stone[k]-row.tile[k])/(row.stone[k]+row.tile[k]);
    row.print=[ratio('before'),ratio('after')];
    row.raw=[ratio('linearBefore'),ratio('linearAfter')];
    assert(Math.abs(old[tag].bands[j].print-row.print[0])<1e-6);
    return row;
  });
  assert(minimum>0);
  return {before:before.rec.files,after:rec.files,minimumGap_px:minimum,
    full:stats(full),insideBoundingBoxes:stats(overlap),outsideBoundingBoxes:stats(other),rows};
}

async function main(){
  const requested=process.argv.slice(3).filter(a=>!a.startsWith('--'));
  const result={};
  for(const tag of (requested.length?requested:tags)){
    const row=await pair(tag);
    result[tag]=row;
    console.log(tag,JSON.stringify([row.minimumGap_px,row.full,row.insideBoundingBoxes,row.outsideBoundingBoxes,
      row.rows.map(r=>r.print)],round));
  }
  if(process.argv.includes('--save')){
    assert.equal(requested.length,0);
    fs.writeFileSync(path.join(archive,'registration.json'),JSON.stringify(result,round,2)+'\n');
  }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
