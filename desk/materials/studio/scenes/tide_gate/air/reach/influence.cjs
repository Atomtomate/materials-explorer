'use strict';
// Post hoc sensitivity test for the two 60-pixel windows, before denoising.
// node scenes/tide_gate/air/reach/influence.cjs CACHE [--save | --available]
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {load,stripes}=require('./meter.cjs');
const {read}=require('../../../trial/surfaces.cjs');
const hash=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const round=(_,v)=>typeof v==='number'?+v.toPrecision(10):v;
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const contrast=(a,b)=>(a-b)/(a+b);
const sort=a=>a.slice().sort((x,y)=>x-y);
const labels=['white','blue'];

function band(raw) {
  const values=sort(raw);
  assert(values.length===60&&values[0]>0);
  const average=mean(values),maximum=values.at(-1),minimum=values[0];
  return {mean:average,median:(values[29]+values[30])/2,trim:mean(values.slice(3,57)),
    minimum,maximum,peakShare:maximum/(60*average),
    oneLess:[(60*average-maximum)/59,(60*average-minimum)/59]};
}

function score(white,blue){
  const w=band(white),b=band(blue);
  // One omission at a time, in either band. Contrast increases with
  // white and decreases with blue, so only their extrema matter.
  const cases=[...w.oneLess.map(x=>contrast(x,b.mean)),...b.oneLess.map(x=>contrast(w.mean,x))];
  return {white:w,blue:b,mean:contrast(w.mean,b.mean),median:contrast(w.median,b.median),
    trim:contrast(w.trim,b.trim),oneLess:[Math.min(...cases),Math.max(...cases)]};
}

function sample(root,stem){
  const f=load(root,stem+'-24');
  assert.equal(f.meta.crop,'scope');
  assert.equal(f.meta.samples,24);
  const q=stripes(f).far;
  const source=read(path.join(root,f.meta.id+'-Natural.exr'),f.w,f.h);
  const out={receipt:f.meta.receipt,blocks:q.blocks,bands:{}};
  for(const k of labels){
    const p=q[k],a=out.bands[k]={box:p.box,y:[],light:[],beam:[]};
    const [l,t,r,b]=p.box;
    for(let y=t;y<b;y++)for(let x=l;x<r;x++){
      const n=(y-f.top)*f.w+x-f.left;
      a.y.push(f.signal[n]);
      a.light.push(.2126*source['Linear.R'][n]+.7152*source['Linear.G'][n]+.0722*source['Linear.B'][n]);
      a.beam.push(f.beam[n]);
    }
    const index=a.y.indexOf(Math.max(...a.y));
    a.peak={pixel:[l+index%(r-l),t+Math.floor(index/(r-l))],value:a.y[index],
      natural:a.light[index],beam:a.beam[index]};
    assert(Math.abs(mean(a.light)-f.bands.far.Natural[labels.indexOf(k)])<1.e-7);
  }
  out.score=score(...labels.map(k=>out.bands[k].y));
  const beamless=labels.map(k=>{
    const a=out.bands[k];
    return mean(a.y)-mean(a.beam);
  });
  out.withoutGroup=contrast(...beamless);
  assert(Math.abs(out.score.mean-q.mean)<1.e-7);
  return [f.key,out];
}

function combined(a,b) {
  const joined=labels.map(k=>a.bands[k].y.map((v,i)=>(v+b.bands[k].y[i])*.5));
  const w=mean(joined[0]),u=mean(joined[1]);
  return {white:w,blue:u,pooled:contrast(w,u),range:[Math.min(a.score.mean,b.score.mean),
      Math.max(a.score.mean,b.score.mean)],blockRange:[Math.min(a.blocks,b.blocks),Math.max(a.blocks,b.blocks)],
      trimmedRange:[Math.min(a.score.trim,b.score.trim),Math.max(a.score.trim,b.score.trim)],
      envelope:[Math.min(a.score.oneLess[0],b.score.oneLess[0]),Math.max(a.score.oneLess[1],b.score.oneLess[1])]};
}

function study(cache,save,available) {
  assert(!(save&&available));
  const full={source:hash(__filename),records:{},sets:{}};
  const fixed=save?{...require('./metrics.json').frames,...require('./angles/metrics.json').frames}:null;
  for(const [list,where] of [[require('./cases.cjs'),'final'],[require('./phase.cjs'),'broad']]){
    const root=path.join(cache,where);
    for(const name of list.filter(k=>k.includes('-scope-'))){
      if(available&&!fs.existsSync(path.join(root,name+'-24.json')))continue;
      const [id,q]=sample(root,name);
      assert(!full.records[id]);
      if(fixed)assert.equal(q.receipt,fixed[id].meta.receipt);
      full.records[id]=q;
    }
  }
  for(const id of Object.keys(full.records).filter(k=>k.endsWith('-1827'))){
    const k=id.slice(0,-5),a=full.records[id],b=full.records[k+'-3929'];
    if(available&&!b)continue;
    const pair=full.sets[k]=combined(a,b);
    console.log(k,'mean',...pair.range.map(v=>v.toFixed(5)),'pooled',pair.pooled.toFixed(5),
           'trim',...pair.trimmedRange.map(v=>v.toFixed(5)),
           'one less',...pair.envelope.map(v=>v.toFixed(5)));
  }
  if(!available)assert.equal(Object.keys(full.sets).length,12);
  if(save)fs.writeFileSync(path.join(__dirname,'influence.json'),JSON.stringify(full,round,2)+'\n');
  return full;
}
if(require.main===module)study(process.argv[2],process.argv.includes('--save'),process.argv.includes('--available'));
module.exports={study,score,combined};
