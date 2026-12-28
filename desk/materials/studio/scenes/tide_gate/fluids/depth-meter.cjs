'use strict';
// Depth cues only. A narrow bright stripe also scores highly, so inspect
// whether a change of view actually produces the intended curved appearance.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {read}=require('../../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {inspect,average,linear,lab}=require('./host-meter.cjs');
const hash=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const original=require('./host-measurements.json');
const args=process.argv.slice(2);
const save=args.includes('--archive');
const light=args.includes('--light');
const shots=save?(light?['night-front','night-left']:['night-front','night-left','dawn-front']):args.slice(2).filter(t=>t!=='--light');
const frames={};
const percentile=(v,f)=>v.slice().sort((a,b)=>a-b)[Math.round(f*(v.length-1))];
const spread=v=>percentile(v,.95)-percentile(v,.05);
const mean=v=>v.reduce((s,n)=>s+n,0)/v.length;

function relief(rec,display){
  const out={};
  for(const name of ['Oil','Aqua']){
    const {centre:[x,y],halfWidth,axis}=rec.roi[name];
    const px=(y-axis[1])/10;
    const L=(i,j,dy)=>lab(display(i,j,.5,dy))[0];
    const line=mm=>{
      const values=[];
      for(let i=Math.round(-.8*halfWidth);i<=Math.round(.8*halfWidth);i++)
        values.push(L(x+i,y-mm*px,1.25));
      return values;
    };
    const med=mm=>percentile(line(mm),.5);
    const base=name==='Oil'?-143:-80;
    const foot=Array.from({length:14},(_,i)=>med(base+i));
    const head=line(22),body=line(-12);
    out[name]={headMedian:percentile(head,.5),headSpread:spread(head),
      bodyMedian:percentile(body,.5),bodySpread:spread(body),heelRange:spread(foot),
      heelPeakOverBody:Math.max(...foot)-med(base+18)};
  }
  // Manually registered 12 × 6 interior of the largest pocket in both
  // views. Exclude its outer dark rim. Match exactly across variants.
  const [x,y]=rec.view==='left'?[361,367]:[372,372];
  const inner=[];
  for(let i=-6;i<6;i++)for(let j=-3;j<3;j++)
    inner.push(lab(display(x+i+.5,y+j+.5,.5,.5))[0]);
  out.pocket={x,y,innerMean:mean(inner),innerSpread:spread(inner)};
  return out;
}

async function sample(dir,tag){
  const file=ext=>path.join(dir,tag+'.'+ext);
  const rec=JSON.parse(fs.readFileSync(file('json'),'utf8'));
  const [w,h]=rec.size;
  assert.equal(hash(file('exr')),rec.raw);
  assert.equal(hash(file('png')),rec.png);
  for(const [name,sum] of Object.entries(rec.source))assert.equal(hash(path.join(__dirname,name)),sum);
  const ch=read(file('exr'),w,h);
  const raw=average(w,h,i=>['R','G','B'].map(c=>ch['Linear.'+c][i]));
  const rgb=await sharp(file('png')).removeAlpha().raw().toBuffer();
  const display=average(w,h,i=>[0,1,2].map(c=>linear(rgb[3*i+c]/255)));
  rec.depth=relief(rec,display);
  rec.meter=inspect(rec,raw,display);
  const m=rec.meter;
  console.log(tag,JSON.stringify(rec.depth,(k,v)=>typeof v==='number'?Number(v.toFixed(2)):v));
  console.log(...['Oil','Aqua'].map(k=>[k,m[k].dE.toFixed(1),m[k].colourFraction.toFixed(3),
      m[k].strongestEdge_mm,m[k].distinct]),m.detail.passed,m.gate1600.passed,m.gate1024.passed);
  return rec;
}
async function main(){
  assert(shots.length>0);
  for(const shot of shots){
    const tag=shot+'-sleeve';
    const a=await sample(args[0],shot+'-arc'),b=await sample(args[1],tag);
    for(const k of ['host','hostSources','omitted','samples','seed','version','device','size',
      'eye','lens','rotation','origin','gate','sky','workLamp','roi'])assert.deepEqual(a[k],b[k]);
    for(const k of ['active','redAreaRadiance','scale','oldTotal','newTotal','readback','emitters'])
      assert.deepEqual(a.model[k],b.model[k]);
    assert.equal(a.raw,original.frames[shot+'-arc'].raw);
    assert(Math.abs(b.model.sleeve.transmittance-(light?.45:.165))<1e-6);
    if(save){
      const id=light?shot+'-light':tag;
      const target=path.join(__dirname,'plates/host',id+'.webp');
      await sharp(path.join(args[1],tag+'.png')).webp({quality:97,chromaSubsampling:'4:4:4'}).toFile(target);
      b.plate=hash(target);
      frames[id]={...b,arcDepth:a.depth,arcReference:shot+'-arc'};
    }
  }
  if(save)fs.writeFileSync(path.join(__dirname,light?'light-measurements.json':'depth-measurements.json'),
    JSON.stringify(frames,(k,v)=>typeof v==='number'?Number(v.toPrecision(8)):v,2)+'\n');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
