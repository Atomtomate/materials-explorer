'use strict';
// Archive only controlled pairs. Meter the original scene-linear samples,
// before denoising, AgX, display quantization and WebP compression.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../../scenes/trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const sets = {
  Chart: ['open','window','lowiron','opal','water','sink','veil','crown','flint','frost'],
  Air: ['dry','mist','forward','motes'],
  Cloud: ['single','bank'],
  Plume: ['still','steam'],
  Bead: ['unlit','beacon'],
  Enamel: ['rest','blue','excited','release','later']
};
const repeats = ['unlit','beacon','forward','motes'];
const digest = data => createHash('sha256').update(data).digest('hex');
const fingerprint = file => digest(fs.readFileSync(file));
const meta = (dir,id) => JSON.parse(fs.readFileSync(path.join(dir,id+'.json'),'utf8'));
const Y = ([r,g,b]) => r*.2126+g*.7152+b*.0722;
const mean = xs => xs.reduce((sum,n) => sum+n,0)/xs.length;
const contrast = (a,b) => (a-b)/(a+b);
const corrected = (white,black) => white.map((v,i) => v-black[i]);

function readFrame(dir,id,record=meta(dir,id)) {
  const [w,h] = record.size;
  const exr = read(path.join(dir,id+'.exr'),w,h);
  const planes = ['R','G','B'].map(k => exr['Linear.'+k]);
  for (const plane of planes) assert.equal(plane?.length,w*h);
  const pixel = (x,y) => y*w+x;
  function region(cx,cy,r,test=()=>true) {
    const acc = [0,0,0];
    let n=0;
    for (let y=Math.floor(cy-r);y<=Math.ceil(cy+r);y++) {
      for (let x=Math.floor(cx-r);x<=Math.ceil(cx+r);x++) {
        const dx=x+.5-cx, dy=y+.5-cy;
        if (dx*dx+dy*dy>r*r || !test(dx,dy)) continue;
        assert(x>=0 && x<w && y>=0 && y<h);
        for (let c=0;c<3;c++) acc[c]+=planes[c][pixel(x,y)];
        n++;
      }
    }
    assert(n>0 && acc.every(Number.isFinite));
    return acc.map(v=>v/n);
  }
  function luma() {
    const v = new Float32Array(w*h), [r,g,b] = planes;
    for (let i=0;i<v.length;i++) v[i]=.2126*r[i]+.7152*g[i]+.0722*b[i];
    return v;
  }
  const p = record.parameters;
  return {w,h,p,planes,region,luma,id};
}

function chart(f) {
  const {w,h,p,region,luma,id} = f;
  const scale=w/p.widthMm;
  const xs=p.centres.map(x=>w/2+x*scale);
  const patches = xs.map(x=>{
    const white = region(x,h/2,5*scale);
    const black = region(x,h/2,12*scale,(u,v)=>u*u+v*v>(10.5*scale)**2);
    return {white,black};
  });
  const result={patches};
  if (p.coefficient) {
    result.direct=p.pathMm.map(mm => p.coefficient.map(k => Math.exp(-mm*.001*k)));
    // The annulus receives scattered light too. Do not equate its subtraction
    // with an isolated ballistic measurement in a scattering medium.
    if (p.component==='absorb') {
      const differences = patches.map(({white,black})=>corrected(white,black));
      result.observed = differences.slice(1).map(v=>v.map((a,i)=>a/differences[0][i]));
      result.error = Math.max(...result.direct.flatMap((v,i)=>
        v.map((a,c)=>Math.abs(a-result.observed[i][c]))));
    }
  }
  if (p.index) {
    const g=luma(), cx=xs[1],cy=h/2;
    // Average each side of the fine rules. Measure a fine white line
    // and its adjacent dark space at each of six spatial locations.
    const marks=[];
    for (const sign of [-1,1]) for (let i=0;i<6;i++) {
      const at = dx => Y(region(cx+sign*(15.5+i*2.7+dx)*scale,cy,
                               2.45*scale, u=>Math.abs(u)<.23*scale));
      marks.push(contrast(at(0),at(1.35)));
    }
    result.lineContrast=mean(marks);
    if (id!=='frost') {
      const r=((p.index-1)/(p.index+1))**2;
      result.oneFace=r;
      result.idealPlate=(1-r)/(1+r);
      result.plate=Y(patches[1].white)/Y(patches[0].white);
      const theta=p.angles[1]*Math.PI/180;
      const inside=Math.asin(Math.sin(theta)/p.index);
      const theoretical=p.thicknessMm*Math.sin(theta-inside)/Math.cos(inside);
      // The centre is the only broad white feature within the first
      // 12 mm of the optical axis. Traverse the central horizontal chord.
      const runs=[];
      let active=null;
      for(let x=Math.round(xs[2]-22*scale); x<=Math.round(xs[2]+22*scale); x++) {
        let v=0;
        for(let y=-2;y<=2;y++) v+=g[(Math.floor(cy)+y)*w+x]/5;
        if(v>.44) {
          if (!active) runs.push(active=[]);
          active.push(x+.5);
        } else active=null;
      }
      runs.sort((a,b)=>b.length-a.length);
      assert(runs[0]?.length>15*scale,'No broad disc '+f.id);
      result.shiftMm=(mean(runs[0])-xs[2])/scale;
      result.predictedMm=theoretical;
    }
  }
  return result;
}

const radii={Bead:.003,Enamel:.002,Air:.0037,Cloud:.014,Plume:.007};
function meter(f) {
  const {w,h,p,region} = f;
  if (p.rig==='Chart') return chart(f);
  const marks={};
  for (const [k,[u,v]] of Object.entries(p.marks)) {
    const rgb = region(u*w,v*h,radii[p.rig]*w);
    marks[k]={rgb,Y:Y(rgb)};
  }
  const result={marks};
  if (p.rig==='Air') result.contrast=['near','mid','far'].map(key=>
    contrast(marks[key+'Light'].Y,marks[key+'Dark'].Y));
  return result;
}

function moteMeter(primary,repeat) {
  // Select six separated, strong increases on the first seed, then measure
  // those exact same positions on the second. This is a persistence check,
  // not a census of all flakes or a noise-free measure of concentration.
  const {size:[w,h]}=meta(primary,'forward');
  function diff(dir) {
    const a=readFrame(dir,'forward').luma(), b=readFrame(dir,'motes').luma();
    for(let i=0;i<a.length;i++) b[i]-=a[i];
    return b;
  }
  function sample(a,x,y) {
    let v=0;
    for(let i=-1;i<=1;i++) for(let j=-1;j<=1;j++) v+=a[(y+i)*w+x+j];
    return v/9;
  }
  const a=diff(primary), options=[];
  for(let y=Math.round(h*.1); y<h*.9; y++) for(let x=Math.round(w*.08); x<w*.92; x++) {
    if(a[y*w+x]<.16) continue;
    const gain=sample(a,x,y);
    if(gain>.12) options.push({x,y,gain});
  }
  options.sort((a,b)=>b.gain-a.gain);
  const fixed=[];
  for(const item of options) {
    if(fixed.every(p=>Math.hypot(p.x-item.x,p.y-item.y)>.05*w)) fixed.push(item);
    if(fixed.length===6) break;
  }
  const b=diff(repeat);
  for(const q of fixed) q.repeat=sample(b,q.x,q.y);
  return fixed;
}

async function halo(dir) {
  // Display codes are appropriate only for this post-process check.
  const {size:[w,h],parameters:{marks:{bead:[u,v]}}}=meta(dir,'beacon');
  const get = name => sharp(path.join(dir,name+'.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
  const a=await get('beacon'), b=await get('beacon-halo');
  assert.equal(a.length,w*h*3);
  assert.equal(b.length,w*h*3);
  const sum=[0,0];
  let n=0;
  for(let y=0;y<h;y++) for(let x=0;x<w;x++){
    const r=Math.hypot(x+.5-u*w,y+.5-v*h)/w;
    if(r<.038||r>.054) continue;
    const i=3*(y*w+x);
    sum[0]+=Y(a.subarray(i,i+3));
    sum[1]+=Y(b.subarray(i,i+3));
    n++;
  }
  return {ring:[.038,.054],codes:sum.map(s=>s/n)};
}

function verify(book) {
  const {frames:f,readings:r,again:b,spots,halo:glow}=book;
  for (const id of ['window','lowiron','opal','water','sink']) {
    assert(r[id].error<.0005,id+' transmission');
    assert(r[id].observed[0].every((v,k)=>v>r[id].observed[1][k]));
  }
  assert(r.lowiron.observed[1][0]>r.window.observed[1][0]);
  assert.deepEqual(r.sink.direct,r.veil.direct);
  for(const i of [1,2]) assert(Y(r.veil.patches[i].black)>Y(r.sink.patches[i].black)+.02);
  for(const id of ['crown','flint']) {
    const m=r[id];
    assert(Math.abs(m.plate-m.idealPlate)<.01,id+' normal plate');
    assert(Math.abs(m.shiftMm-m.predictedMm)<.34,id+' lateral shift');
  }
  assert(r.flint.shiftMm>r.crown.shiftMm);
  assert(r.frost.lineContrast<r.crown.lineContrast*.45);
  assert(r.mist.contrast[0]>r.mist.contrast[2]+.12);
  for(const key of ['nearDark','midDark','farDark']) assert(r.mist.marks[key].Y>r.dry.marks[key].Y);
  assert.strictEqual(f.mist.parameters.scattering,f.forward.parameters.scattering);
  assert.strictEqual(f.forward.parameters.anisotropy,f.motes.parameters.anisotropy);
  assert.equal(spots.length,6);
  assert(spots.filter(s=>s.repeat>.09).length>=4,'Few flecks repeated');
  assert(r.steam.marks.veil.Y>r.still.marks.veil.Y+.025);
  assert.equal(f.bank.parameters.field,f.single.parameters.field);
  assert(r.bank.marks.core.Y>r.single.marks.core.Y+.035);
  for(const trial of [r,b]) {
    const delta=patch=>trial.beacon.marks[patch].Y-trial.unlit.marks[patch].Y;
    assert(delta('outside')>.05 && delta('lit')>.1);
    assert(delta('outside')>delta('shadow')+.04);
  }
  assert(glow.codes[1]>glow.codes[0]+1);
  const green=(a,key)=>r[a].marks[key].rgb[1];
  assert(green('excited','promptTop')>green('blue','promptTop')+1);
  assert(Math.abs(green('release','promptTop')-green('rest','promptTop'))<.15);
  assert(green('release','storedTop')>green('later','storedTop'));
  assert(green('later','storedTop')>green('rest','storedTop')+.15);
  assert(green('excited','promptBase')<green('excited','promptTop')*.2);
  return true;
}

async function archive(primary,repeat,dest) {
  const frames={},readings={},again={},sources={},second={};
  const reference=meta(primary,'open');
  const repeatsSeed=meta(repeat,'beacon').seed;
  assert.notEqual(reference.seed,repeatsSeed);
  const ids = Object.values(sets).flat();
  const temp = path.join(dest,'plates');
  fs.mkdirSync(temp,{recursive:true});
  const outputs = {};
  async function webp(id) {
    const file = path.join(temp,id+'.webp');
    const data = await sharp(path.join(primary,id+'.png')).toColourspace('srgb')
      .webp({quality:94,smartSubsample:true,effort:5}).toBuffer();
    fs.writeFileSync(file,data);
    outputs[id]={bytes:data.length,sha256:digest(data)};
  }
  for(const id of ids.concat(repeats)) {
    const other=!!frames[id];
    const dir=other?repeat:primary;
    const record=meta(dir,id);
    const {size,seed,device,version,samples,volumeBounces,parameters,exposure,files,source}=record;
    assert.equal(record.tag,id);
    assert.equal(record.parameters.rig,Object.keys(sets).find(k=>sets[k].includes(id)));
    assert.deepEqual(size,reference.size);
    assert.deepEqual(device,reference.device);
    assert.equal(version,reference.version);
    assert.equal(seed,other?repeatsSeed:reference.seed);
    const previous=meta(primary,sets[parameters.rig][0]);
    assert.equal(samples,previous.samples);
    assert.equal(exposure,previous.exposure);
    if(other) assert.deepEqual(parameters,frames[id].parameters);
    for(const [name,sha] of Object.entries(source)) {
      assert(/^[a-z]+\.py$/.test(name));
      assert.equal(fingerprint(path.join(__dirname,name)),sha,'Modified source '+name+' for '+id);
      sources[name]=sha;
    }
    for(const name of [id+'.png',id+'.exr',...(id==='beacon'?['beacon-halo.png']:[])]) {
      assert.equal(fingerprint(path.join(dir,name)),files[name],name);
    }
    const measurement=meter(readFrame(dir,id,record));
    if(other) {
      again[id]=measurement;
      second[id]=files;
    } else {
      frames[id]={samples,volumeBounces,parameters,exposure,files};
      readings[id]=measurement;
      await webp(id);
      if(id==='beacon') await webp('beacon-halo');
    }
    console.log(other?'Repeat':'Plate',id,measurement.error??'');
  }
  const {version,device,size,seed}=reference;
  const book={format:1,version,device,size,seed,repeatsSeed,radii,
              sources,frames,readings,again,second,outputs,
              spots:moteMeter(primary,repeat),halo:await halo(primary)};
  verify(book);
  // Preserve all source coefficients, small k values and input digests.
  const json=JSON.stringify(book,null,2);
  fs.writeFileSync(path.join(dest,'evidence.js'),
    "((data) => {\n  if (typeof module === 'object' && module.exports) module.exports = data;\n"+
    "  else globalThis.BenchEvidence = data;\n})("+json+");\n");
  console.log(Object.keys(outputs).length,'plates verified from',ids.length,'exposures and',repeats.length,'independent repeats');
}

if(require.main===module) {
  const [primary,repeat,dest]=process.argv.slice(2);
  if(!primary||!repeat||!dest) throw Error('Expected directories PRIMARY REPEAT DEST');
  archive(primary,repeat,dest).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={sets,repeats,meta,meter,readFrame,moteMeter,halo,verify};
