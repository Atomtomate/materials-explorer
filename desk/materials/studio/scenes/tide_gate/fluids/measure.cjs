'use strict';
// Capture and check the linear passes. AgX and denoising affect the prints alone.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const hash = f => createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const Y = ([r,g,b])=>.2126*r+.7152*g+.0722*b;
const avg = xs => xs.reduce((a,b)=>a+b)/xs.length;
const round = x=>Number(x.toFixed(5));
const dir = process.argv[2];
const publish = process.argv.includes('--publish');
const cases = ['field','control','off','day','night','angle','flat','solid',
               'native','native-day','native-night','square','slant'];
const frames = {};

function sample(id) {
  const file = ext => path.join(dir,id+'.'+ext);
  const rec = JSON.parse(fs.readFileSync(file('json'),'utf8'));
  const [w,h] = rec.size;
  assert.equal(hash(file('exr')),rec.raw);
  assert.equal(hash(file('png')),rec.png);
  const channels = read(file('exr'),w,h);
  const planes = ['R','G','B'].map(key=>channels['Linear.'+key]);
  function roi(x,y,dx,dy=dx) {
    const total = [0,0,0];
    let count = 0;
    for(let i=Math.ceil(x-dx-.5);i<x+dx-.5;i++) {
      for(let j=Math.ceil(y-dy-.5);j<y+dy-.5;j++) {
        assert(i>=0 && j>=0 && i<w && j<h);
        for(let c=0;c<3;c++) total[c]+=planes[c][j*w+i];
        count++;
      }
    }
    assert(count>0 && total.every(Number.isFinite));
    return total.map(x=>x/count);
  }
  return {rec,w,h,roi,planes};
}

function meter(f) {
  const scale = f.w/150;
  return Object.fromEntries(Object.entries(f.rec.parameters.roi).map(([k,[x,y]])=>{
    const radius = scale*({scale:1.55, oil:4, aqua:3, jewel:8, pilot:6}[k]||2);
    const v=f.roi(x,y,radius);
    return [k,{rgb:v.map(round),Y:round(Y(v)),center:[x,y],halfWidth:round(radius)}];
  }));
}

function chart(f) {
  const {rows,angle,scale_px_mm:s} = f.rec.parameters;
  const a = angle*Math.PI/180, ca = Math.cos(a);
  const report = {};
  for (const [j,[name,d,n,loss]] of rows.entries()) {
    const b = Math.asin(Math.sin(a)/n);
    const L = d/Math.cos(b), delta = d*(Math.tan(a)-Math.tan(b));
    const y = (30*j+15)*s;
    const white = f.roi(55*s,y,30*s,7*s);
    const expected = loss?.map(k=>Math.exp(-k*L*.001)) || [1,1,1];
    const ref = name==='ruby' ? 'polished' : name+'-clear';
    const ratio = loss ? white.map((v,i)=>v/report[ref].white[i]) : null;
    // Find the leftmost falling 50% step with no Snell prediction in the fit.
    let prev, edge;
    for (let i=Math.floor(125*s);i<180*s;i++) {
      const t=Y(f.roi(i+.5,y,.5,8*s))/Y(white);
      if (prev>=.5 && t<.5) {
        edge=((i-.5+(prev-.5)/(prev-t))/s-150)/ca;
        break;
      }
      prev=t;
    }
    const bar = offset=>avg([0,1,2,3,4].map(i=>{
      const x=(150+(delta+44+16*i+offset)*ca)*s;
      return Y(f.roi(x,y,1.8*ca*s,6*s));
    }));
    const light=bar(0), dark=bar(8);
    report[name] = {white:white.map(round), path_mm:round(L),
      predictedShift_mm:round(delta), observedShift_mm:edge==null ? null : round(edge),
      stripeContrast:round((light-dark)/(light+dark)), barY:[light,dark].map(round)};
    if (loss) Object.assign(report[name],{predictedInternal:expected.map(round),
        ratioToClear:ratio.map(round), maxError:round(Math.max(...ratio.map((v,i)=>Math.abs(v-expected[i]))))});
  }
  return report;
}

function difference(other, key, dx, dy) {
  const a=frames.field, b=frames[other], s=a.w/150;
  const [x,y]=a.rec.parameters.roi[key];
  const values=[];
  for(let i=Math.round(x-dx*s);i<Math.round(x+dx*s);i++)
    for(let j=Math.round(y-dy*s);j<Math.round(y+dy*s);j++)
      values.push(Math.abs(Y(a.roi(i+.5,j+.5,.5))-Y(b.roi(i+.5,j+.5,.5))));
  return round(avg(values));
}

async function main() {
  const out={frames:{},meter:{},chart:{}};
  const ids = publish ? cases : process.argv.slice(3);
  assert(ids.length);
  for(const id of ids) {
    const f=frames[id]=sample(id);
    const {rec}=f;
    if(rec.parameters.rows) out.chart[id]=chart(f);
    else out.meter[id]=meter(f);
    if(!publish) continue;
    for(const [name,sum] of Object.entries(rec.source)) assert.equal(hash(path.join(__dirname,name)),sum);
    for(const prop of ['seed','samples','device','blender']) assert.deepEqual(rec[prop],frames.field.rec[prop]);
    if (rec.parameters.roi && !id.startsWith('native')) assert.deepEqual(rec.size,frames.field.rec.size);
    const {parameters,png,...meta}=rec;
    out.frames[id]=meta;
  }
  if(!publish) return console.log(JSON.stringify({gauge:out.meter,chart:out.chart},null,2));
  for (const angle of ['square','slant']) {
    const probe=out.chart[angle];
    for(const key of ['oil','aqua','ruby']) assert(probe[key].maxError<.035);
    for(const key of ['oil-clear','aqua-clear','polished']) {
      const row = probe[key];
      assert(row.observedShift_mm!==null && Math.abs(row.observedShift_mm-row.predictedShift_mm)<.85);
    }
    assert(probe.frost.stripeContrast<probe.polished.stripeContrast-.22 && Y(probe.frost.white)>.3);
  }
  const {field,off,control}=out.meter;
  for (const [id,f] of Object.entries(frames)) {
    const p=f.rec.parameters;
    if (p.rows) continue;
    assert.equal(p.pilot,!['day','native-day','off'].includes(id));
    assert.equal(p.state,id==='control'?'control':'field');
    assert.equal(p.oilPockets,id==='solid'?0:6);
    if(id!=='angle' && !id.startsWith('native')) assert.deepEqual(p.roi,frames.field.rec.parameters.roi);
  }
  for(const k of ['oil','aqua','jewel','pilot']) assert(field[k].Y>1.3*off[k].Y);
  assert(field.oil.rgb[0]>2*field.oil.rgb[1] && field.aqua.rgb[1]>2*field.aqua.rgb[0]);
  assert(field.oil.rgb[2]<control.oil.rgb[2]/2 && field.aqua.rgb[0]<control.aqua.rgb[0]/2);
  out.meanAbsDeltaY={
    oilRim: difference('flat','oilTop',13,4),
    aquaRim: difference('flat','aquaTop',9,4),
    bubble: difference('solid','bubble',6,6),
    remotePatch: difference('solid','oil',6,4)
  };
  assert(out.meanAbsDeltaY.oilRim>.02 && out.meanAbsDeltaY.aquaRim>.02);
  assert(out.meanAbsDeltaY.bubble>out.meanAbsDeltaY.remotePatch+.02);
  for(const id of ['native','native-day','native-night']) {
    const {oil,aqua}=out.meter[id];
    assert(oil.rgb[0]>oil.rgb[2] && aqua.rgb[2]>aqua.rgb[0]);
  }
  const plates=path.join(__dirname,'plates');
  fs.mkdirSync(plates,{recursive:true});
  for(const id of ids) {
    const target=path.join(plates,id+'.webp');
    const info=await sharp(path.join(dir,id+'.png')).webp({quality:96,chromaSubsampling:'4:4:4'}).toFile(target);
    assert.deepEqual([info.width,info.height],out.frames[id].size);
    out.frames[id].plate=hash(target);
  }
  fs.writeFileSync(path.join(__dirname,'measurements.json'),JSON.stringify(out,null,2)+'\n');
  console.log('Verified',ids.length,'plates',out.meanAbsDeltaY);
}
main().catch(e=>{console.error(e);process.exitCode=1;});
