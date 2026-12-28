'use strict';
// node scenes/tide_gate/synthesis/lamps.cjs PATH_TO_JOINT
// Compare Pilot light in the exact same flower and rope masks. Count Cabin
// glints at multiple thresholds. Neither meter writes to the original archive.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {round,digest}=require('./groups.cjs');
const {opens}=require('../bench/landing.cjs');
const {load}=require('../bench/mosaic.cjs');
const checks=require('../bench/lanterns.cjs');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));
const sum=v=>v.reduce((a,b)=>a+b,0);
const mean=v=>sum(v)/v.length;
const median=v=>{const s=v.slice().sort((a,b)=>a-b),k=s.length>>1;return (s[k]+s[(s.length-1)>>1])/2};
function pair(a,b){
  const delta=a.map((v,i)=>b[i]-v);
  const pos=delta.map(v=>Math.max(0,v)).sort((x,y)=>y-x);
  const n=Math.ceil(.1*a.length);
  return {n:a.length,change:mean(delta),median:median(delta),increased:delta.filter(v=>v>0).length,
    topN:n,sharePositive:sum(pos.slice(0,n))/sum(pos),negative:sum(delta.filter(v=>v<0))};
}
async function flowers(root){
  checks.petals(root);
  const dir=path.join(root,'model-9');
  const label=read(path.join(dir,'dock-mask.json'));
  const ids=fs.readFileSync(path.join(dir,'dock-mask.bin'));
  const proof=read(path.join(dir,'lamp.json'));
  const sets={},rows={};
  for(const key of ['bloom','rope','leaves','deck']){
    const k=label.keys.indexOf(key),ix=[];
    for(const [i,v] of ids.entries())if(v===k)ix.push(i);
    assert.equal(ix.length,label.counts[key]);sets[key]=ix;
  }
  const sources={};
  for(const variant of ['solid','slits','side']){
    const name='night-'+variant;
    const {rec,pixels,display}=await load(dir,name),pilot=opens(dir,name,rec,'Pilot');
    assert.deepEqual(rec.clip,label.clip);assert.equal(ids.length,pilot.length);
    sources[variant]=digest(path.join(dir,name+'.json'));
    for(const [key,ix] of Object.entries(sets)){
      const sample=rows[key]??={};
      const current=sample[variant]={};
      for(const [k,v] of Object.entries({pilot,pixels,display})){
        const values=ix.map(i=>v[i]);
        assert(Math.abs(mean(values)-proof.frames[variant].receiver[key][k].mean)<1e-8);
        current[k]=values;
      }
    }
  }
  const observations={};
  for(const [key,frames] of Object.entries(rows)){
    const site=observations[key]={};
    for(const k of ['pilot','pixels','display']){
      const [a,b,c]=['solid','slits','side'].map(t=>frames[t][k]);
      const n=Math.ceil(c.length*.1);
      const brightest=sum(c.slice().sort((a,b)=>b-a).slice(0,n));
      site[k]={mean:[mean(a),mean(b),mean(c)],median:[median(a),median(b),median(c)],
        shareBrightest:brightest/sum(c),down:pair(a,b),side:pair(b,c)};
    }
  }
  return {sources,mask:label.digest,observations};
}
function launch(root){
  const trial=checks.launch(root);
  const result={};
  for(const key of ['compass-1/night-windows','compass-1/night-ports','compass-2/night-boarding']){
    const dir=path.join(root,path.dirname(key)),name=path.basename(key);
    const rec=checks.frame(dir,name),c=opens(dir,name,rec,'Cabin');
    const [ox,oy]=rec.clip;
    const tests={};
    for(const limit of [.1,.2,.4,.8]){
      let n=0,passed=0,longest=0;
      for(let y=Math.floor(363*1.5)-oy;y<Math.ceil(372*1.5)-oy;y++){
        let run=0;
        for(let x=Math.floor(588*1.5)-ox;x<Math.ceil(639*1.5)-ox;x++){
          const v=c[y*rec.size[0]+x];assert(Number.isFinite(v));
          n++;
          if(v>limit){run++;passed++;longest=Math.max(longest,run)}else run=0;
        }
      }
      assert.equal(n,1078);
      tests[limit]={n,passed,longest};
    }
    result[name]={receipt:digest(path.join(dir,name+'.json')),tests};
  }
  assert.equal(trial.controls.length,3);
  return result;
}
async function board(root){
  const dir=path.join(root,'berth-2'),base=path.join(root,'model-9');
  const label=read(path.join(base,'dock-mask.json'));
  const ids=fs.readFileSync(path.join(base,'dock-mask.bin'));
  const proof=read(path.join(dir,'lamp.json'));
  assert.equal(digest(path.join(base,'dock-mask.bin')),proof.mask);
  assert.equal(proof.mask,label.digest);
  const frames=[],sources=[];
  for(const name of ['night-boardoff','night-departure']){
    const f=await load(dir,name),r=f.rec;
    assert.deepEqual(r.clip,label.clip);
    assert.deepEqual(r.size,[689,385]);assert.equal(r.seed,1827);assert.equal(r.samples,72);
    assert.equal(r.parts.departure.circuit,'Pilot');
    assert.equal(r.parts.departure.lit,frames.length===1);
    assert.deepEqual(r.parts.departure.power,frames.length?[7.85,4.52]:[0,0]);
    for(const k of ['frame.py','quay.py','skirt.py','iris.py','paint.py','swing.py','joinery.py','wick.py'])
      assert.equal(r.source[k],label.source[k]);
    f.pilot=opens(dir,name,r,'Pilot');
    frames.push(f);sources.push(digest(path.join(dir,name+'.json')));
  }
  const [a,b]=frames;
  checks.held(a.rec,b.rec,['boardoff','departure']);
  for(const k of Object.keys(a.rec.parts))if(k!=='departure')assert.deepEqual(a.rec.parts[k],b.rec.parts[k]);
  const sites={};
  for(const name of proof.receivers){
    const ix=[];
    if(name==='inside'){
      for(let y=255;y<307;y++)for(let x=282;x<392;x++)ix.push(y*689+x);
    }else{
      const k=label.keys.indexOf(name);assert(k>0);
      for(const [i,v] of ids.entries())if(v===k)ix.push(i);
      assert.equal(ix.length,label.counts[name]);
    }
    const row=sites[name]={};
    for(const channel of ['pilot','pixels','display']){
      const [x,y]=frames.map(f=>ix.map(i=>f[channel][i]));
      const off=mean(x),on=mean(y);
      assert(Math.abs(off-proof.frames.boardoff.receiver[name][channel].mean)<1e-8);
      assert(Math.abs(on-proof.frames.departure.receiver[name][channel].mean)<1e-8);
      row[channel]={off,on,...pair(x,y)};
    }
  }
  return {sources,mask:proof.mask,sites};
}
async function inspect(dir,mode='fittings'){
  assert(['fittings','--board'].includes(mode));
  const output=mode==='--board'?await board(dir):{lamp:await flowers(dir),cabin:launch(dir)};
  // Print values can be above 100. Their paired changes can be far below one code.
  const precision=mode==='--board'?n=>Number(n.toPrecision(11)):round;
  return JSON.parse(JSON.stringify(output,(_,n)=>typeof n==='number'?precision(n):n));
}
if(require.main===module)inspect(process.argv[2],process.argv[3]).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={inspect};
