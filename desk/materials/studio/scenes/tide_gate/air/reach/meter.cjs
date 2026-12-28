'use strict';
// node scenes/tide_gate/air/reach/meter.cjs DIR [--other=DIR] [--rays=FILE] [--map=FILE] [--save] [TAG ...]
// Read linear, full-float Cycles passes. The PNGs are for display only.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const windows = require('./windows.json'), lock = require('./lock.json');
const digest = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const round = (_,v) => typeof v==='number' ? +v.toPrecision(8) : v;
const sort = a => a.slice().sort((x,y)=>x-y);
const mean = a => a.reduce((x,y)=>x+y,0)/a.length;
const median = a => {const v=sort(a); return (v[(v.length-1)>>1]+v[v.length>>1])*.5;};
const contrast = (a,b) => (a-b)/(a+b);
const luma = ([r,g,b])=>.2126*r+.7152*g+.0722*b;
const Y = planes => Float64Array.from(planes[0],(v,i)=>.2126*v+.7152*planes[1][i]+.0722*planes[2][i]);
const sha = filename=>digest(path.join(__dirname,filename));
const bodyHash = data=>createHash('sha256').update(JSON.stringify(data)).digest('hex');
const json = file=>JSON.parse(fs.readFileSync(file,'utf-8'));

function load(dir, id) {
  const name = id+'.json';
  const file = path.join(dir,name);
  const rec = json(file);
  assert.deepEqual(rec.source,lock.host);
  assert.equal(rec.hostLock,sha('lock.json'));
  assert.equal(rec.driver,sha('harbour.py'));
  if(rec.state==='original') assert.equal(rec.variantHash,lock.t1);
  if(rec.state==='open') assert.equal(rec.variantHash,null);
  assert.deepEqual(rec.camera,[[0,-3.4,1.64],[0,15,1.8608],32]);
  assert.equal(id,[rec.mood,rec.state,rec.crop,rec.lights.Beam?'on':'off',rec.seed,rec.samples].join('-'));
  assert.deepEqual(rec.parts.port.buoys,windows.buoys);
  assert.equal(rec.totalObjects,rec.objects+rec.airObjects);
  const {air,...others}=rec.parts;
  assert.equal(rec.airObjects,air?.banks?.length??0);
  if(air) assert.equal(air.emitters,0);
  const beamSpec=others.port.lights.Beam;
  assert.equal(beamSpec.watts,rec.lights.Beam?64000:0);
  assert.equal(beamSpec.emission,rec.lights.Beam?42:0);
  assert.equal(beamSpec.degrees,12.8);
  const {watts,emission,...geometry}=beamSpec;
  const beamState={watts,emission};
  // Only ignore the two controlled scalar outputs and the T1 banks.
  others.port.lights.Beam=geometry;
  const neighbours=bodyHash([others,rec.natural,rec.objects,rec.vertices,rec.faces]);
  for(const [name,value] of Object.entries(rec.lights))
    if(name!=='Beam') assert.equal(value,rec.mood!=='day');
  if(rec.mood==='dawn') assert.equal(rec.natural.azimuth,22.5);
  if(rec.mood==='day') assert(!Object.values(rec.lights).some(Boolean));
  const [left,top,right,bottom]=rec.rect;
  const w=right-left,h=bottom-top;
  const input = k=>{
    const f=path.join(dir,k);
    assert.equal(digest(f),rec.files[k],k+' mismatch');
    return f;
  };
  const planes = suffix=>{
    const p=read(input(id+suffix+'.exr'),w,h);
    return ['R','G','B'].map(k=>p['Linear.'+k]);
  };
  const rgb=planes(''), signal=Y(rgb), sums=rgb.map(()=>new Float64Array(w*h));
  let beam;
  const peaks={},circuit={},bands={};
  for(const group of rec.lightgroups) {
    const groupRGB=planes('-'+group);
    if(group==='Beam') beam=Y(groupRGB);
    // The night image can reverse the near and middle contrast order
    // even with T1 absent. Resolve the incident circuits separately.
    if(rec.crop!=='bank'){
      const ys=group==='Beam'?beam:Y(groupRGB);
      const paint=stripes({left,top,w,h,scale:rec.size[0]/1536,signal:ys,beam:ys,rgb:groupRGB});
      for(const [name,q] of Object.entries(paint)){
        (bands[name]??={})[group]=[q.white.mean,q.blue.mean];
      }
    }
    if(rec.crop==='inlet'){
      // Discriminate the orange and blue lighthouse throws from the gate.
      // These are group contributions, including indirect illumination.
      for(const key of ['nearPupil','nearBlue','farPupil','warmThrow','beamPupil','shaft','darkAir',
                        'windward','lowerHook','waterHit','throughGate','pierShadow']){
        const [l,t,r,b]=windows.areas[key];
        let total=0;
        const [R,G,B]=groupRGB;
        for(let y=t;y<b;y++)for(let x=l;x<r;x++){
          const i=(y-top)*w+x-left;
          total+=.2126*R[i]+.7152*G[i]+.0722*B[i];
        }
        (circuit[key]??={})[group]=total/((r-l)*(b-t));
      }
    }
    let peak=0;
    for(let c=0;c<3;c++) for(let i=0;i<w*h;i++) {
      const v=groupRGB[c][i];
      sums[c][i]+=v;
      peak=Math.max(peak,Math.abs(v));
    }
    assert(Number.isFinite(peak));
    if(rec.lights[group]===false) assert.equal(peak,0,'Disabled group '+group+' emitted');
    peaks[group]=peak;
  }
  assert(beam && Object.keys(rec.lights).every(n=>Object.hasOwn(peaks,n)));
  let residual=0, energy=0;
  for(let c=0;c<3;c++) for(let i=0;i<w*h;i++) {
    energy+=Math.abs(rgb[c][i]);
    residual+=Math.abs(rgb[c][i]-sums[c][i]);
  }
  assert(energy>0 && residual/energy<1e-5,'Combined differs from the sum of groups');
  const png=input(id+'.png');
  // The frozen driver uses its 'wind' slot for all external modules. Keep
  // the raw identifier, then give each proof a unique human-facing name.
  const state=['wall','broad','drift'].includes(air?.variant)?air.variant:rec.state;
  const key=id.split('-').slice(0,-1).join('-').replace('-wind-','-'+state+'-');
  const meta = {id,receipt:digest(file),size:[w,h],gate:rec.size,rect:rec.rect,crop:rec.crop,
    state,slot:rec.state,mood:rec.mood,lights:rec.lights,solar:[rec.natural.azimuth,rec.natural.elevation],
    device:rec.device,version:rec.version,seed:rec.seed,samples:rec.samples,
    volumeBounces:rec.volumeBounces,ev:rec.exposure,indirectClamp:rec.clampIndirect,
    variant:rec.variantHash,airObjects:rec.airObjects,objects:rec.totalObjects,neighbours,beamState,
    banks:bodyHash(air?.banks??null),sunAngle:rec.natural.angle,energy:rec.natural.energy,
    secondsAfterQueue:rec.secondsAfterQueue,secondsWithQueue:rec.wallIncludingQueue,
    relativeResidual:residual/energy,peaks};
  return {key,png,w,h,left,top,scale:rec.size[0]/1536,signal,beam,rgb,meta,circuit,bands};
}

function at(f,[x,y,r,b]) {
  const a=x-f.left, c=r-f.left, t=y-f.top, d=b-f.top;
  if(a<0||t<0||c>f.w||d>f.h) return null;
  assert(c>a && d>t);
  const indices=[], nx=Math.min(3,c-a), ny=Math.min(3,d-t);
  const groups=Array.from({length:nx*ny},()=>[]);
  for(let j=t;j<d;j++)for(let i=a;i<c;i++) {
    const n=j*f.w+i;
    indices.push(n);
    groups[Math.floor((j-t)*ny/(d-t))*nx+Math.floor((i-a)*nx/(c-a))].push(f.signal[n]);
  }
  const pixels=indices.map(i=>f.signal[i]);
  return {box:[x,y,r,b],n:pixels.length,rows:d-t,mean:mean(pixels),blocks:median(groups.map(mean)),
    median:median(pixels),rgb:f.rgb.map(c=>mean(indices.map(i=>c[i]))),beam:mean(indices.map(i=>f.beam[i]))};
}

function stripes(f) {
  const result={};
  const {halfWidth,halfHeight}=windows.stripes;
  for (const [i,[x,y]] of windows.buoys.entries()) {
    const pair={};
    for(const k of ['white','blue']) {
      const [z,r] = windows.stripes[k], d=y-r+3.4, v=z-1.64;
      const ppm=f.scale*1536*32/36/(d+.012*v);
      const u=768*f.scale+ppm*Math.hypot(1,.012)*x;
      const centre=432*f.scale+ppm*(.012*d-v);
      const box=[u-halfWidth*ppm,centre-halfHeight*ppm,u+halfWidth*ppm,centre+halfHeight*ppm]
        .map(e=>Math.ceil(e-.5));
      pair[k]=at(f,box);
    }
    if(!pair.white || !pair.blue) continue;
    for(const k of ['mean','blocks']) pair[k]=contrast(pair.white[k],pair.blue[k]);
    result[['near','middle','far'][i]]=pair;
  }
  return result;
}

async function display(f,file) {
  const {data,info} = await sharp(file).removeAlpha().toColourspace('srgb')
    .raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[f.w,f.h,3]);
  // Eight-bit code differences for readability only, not linear energy.
  const rgb=[0,1,2].map(c=>Uint8Array.from({length:f.w*f.h},(_,i)=>data[3*i+c]));
  const found=stripes({...f,rgb,signal:Y(rgb)});
  return Object.fromEntries(Object.entries(found).map(([k,p])=>
    [k,{white:p.white.mean,blue:p.blue.mean,step:p.white.mean-p.blue.mean,
        mean:p.mean,blocks:p.blocks}]));
}

function exportLinear(dir, f) {
  const target=path.join(dir,'linear');
  fs.mkdirSync(target,{recursive:true});
  const rgba=new Float32Array(f.w*f.h*4);
  for(let y=0;y<f.h;y++) for(let x=0;x<f.w;x++) {
    const i=y*f.w+x, o=4*((f.h-y-1)*f.w+x);
    for(let k=0;k<3;k++) rgba[o+k]=f.rgb[k][i];
    rgba[o+3]=1;
  }
  fs.writeFileSync(path.join(target,f.meta.id+'.rgba'),Buffer.from(rgba.buffer));
}

// A box-filter footprint for comparison to a true native exposure. The
// native Cycles reconstruction kernel and random samples differ.
function reduce4(f) {
  function box(a) {
    const v=new Float64Array(f.w*f.h/16);
    for(let y=0;y<f.h;y++) for(let x=0;x<f.w;x++)
      v[(y>>2)*(f.w>>2)+(x>>2)]+=a[y*f.w+x]/16;
    return v;
  }
  return {w:f.w/4,h:f.h/4,left:f.left/4,top:f.top/4,scale:f.scale/4,
          signal:box(f.signal),beam:box(f.beam),rgb:f.rgb.map(box)};
}

function atMask(f,mask) {
  const indices=[];
  for(const [y,x0,x1] of mask.scanlines)
    for(let x=x0;x<x1;x++)indices.push(f.w*(y-f.top)+x-f.left);
  assert.equal(indices.length,mask.pixels);
  return indices;
}

function inspect(f, mask,water) {
  const areas={};
  for(const [key,box] of Object.entries(windows.areas)) {
    const patch=at(f,box.map(q=>Math.round(q*f.scale)));
    if(patch) areas[key]=patch;
  }
  const stats={meta:f.meta,stripes:stripes(f),bands:f.bands,areas};
  if(f.meta.crop==='scope') stats.filtered=stripes(reduce4(f));
  if(f.meta.crop!=='inlet') return stats;
  stats.circuit=f.circuit;
  // Sensitivity to the bright side of the nearest mooring light at night.
  // Keep the entire registered window as the primary measurement.
  stats.nearColumns={};
  for(const band of ['white','blue']){
    const [x,y,r,b]=stats.stripes.near[band].box;
    stats.nearColumns[band]=Array.from({length:r-x},(_,i)=>at(f,[x+i,y,x+i+1,b]).mean);
  }
  stats.rockEdge={weber:1-areas.nearRock.mean/areas.rockWater.mean,
                  blocks:1-areas.nearRock.blocks/areas.rockWater.blocks};
  for(const [name,target] of Object.entries(water??{})){
    const indices=atMask(f,target),values=indices.map(i=>f.signal[i]);
    areas[name]={n:indices.length,mean:mean(values),median:median(values),
      rgb:f.rgb.map(c=>mean(indices.map(i=>c[i]))),beam:mean(indices.map(i=>f.beam[i]))};
  }
  if(mask) {
    const q=atMask(f,mask).map(i=>f.signal[i]);
    assert(q.length===mask.pixels && q.every(Number.isFinite));
    const a=areas.port.mean,b=areas.starboard.mean,v=mean(q);
    stats.hull={n:q.length,mean:v,median:median(q),port:1-v/a,starboard:1-v/b,
      both:1-2*v/(a+b)};
  }
  return stats;
}

function difference(on,off,names,masks={}) {
  const result={};
  assert.deepEqual(on.meta.rect,off.meta.rect);
  for(const k of [...names,...Object.keys(masks)]) {
    let indices=[];
    if(masks[k])indices=atMask(on,masks[k]);
    else {
      const [x0,y0,x1,y1]=windows.areas[k];
      for(let y=y0;y<y1;y++) for(let x=x0;x<x1;x++)
        indices.push((y-on.top)*on.w+x-on.left);
    }
    const q=indices.map(i=>on.signal[i]-off.signal[i]),beams=indices.map(i=>on.beam[i]);
    const signed=mean(q), absolute=mean(q.map(Math.abs)), direct=mean(beams);
    const sorted=sort(beams);
    result[k]={signed,absolute,group:direct,residual:signed-direct,median:median(q),
      groupMedian:median(beams),groupP95:sorted[Math.ceil(.95*sorted.length)-1],
      brightestShare:direct?sorted.at(-1)/(direct*sorted.length):0};
  }
  return result;
}

// Counterfactual of keeping each open pixel's radiance and applying
// only its centre ray's T1 survival. The remainder also contains changed
// surface illumination, filtering, reflection and sampling noise.
function survival(frame,open,rays) {
  const {state,gate}=frame.meta;
  assert.deepEqual(frame.meta.rect,open.meta.rect);
  const patches=rays.coverage[gate[0]];
  const records={};
  for(const [name,q] of Object.entries(stripes(frame))) {
    const number=['near','middle','far'].indexOf(name)+1;
    const pair={};
    for (const colour of ['white','blue']) {
      const patch=patches['buoy'+number+'-'+colour], T=patch[state];
      assert.deepEqual(q[colour].box,patch.box);
      assert.equal(T.length,q[colour].n);
      const [x0,y0,x1,y1]=patch.box;
      const clear=[],direct=[];
      let n=0;
      for(let y=y0;y<y1;y++) for(let x=x0;x<x1;x++) {
        const idx=(y-open.top)*open.w+x-open.left;
        clear.push(open.signal[idx]);
        direct.push(open.signal[idx]*T[n++]);
      }
      const value=mean(direct),measured=q[colour].mean;
      pair[colour]={T:mean(T),range:[Math.min(...T),Math.max(...T)],
        clear:mean(clear),attenuated:value,measured,remainder:measured-value};
    }
    for(const k of ['clear','attenuated','measured'])
      pair[k]=contrast(pair.white[k],pair.blue[k]);
    records[name]=pair;
  }
  return records;
}

function profile(frame,open) {
  assert.deepEqual(frame.meta.rect,open.meta.rect);
  const {xFirst,xLast,dx,yFirst,yLast,dy,halfWidth:a,halfHeight:b}=windows.horizontalProfile;
  const grid=[], peaks=[], heights=[];
  for(let x=xFirst;x<=xLast;x+=dx) {
    const values=[];
    for(let y=yFirst;y<=yLast;y+=dy) {
      const box=[x-a,y-b,x+a,y+b];
      values.push(at(frame,box).blocks-at(open,box).blocks);
    }
    const peak=Math.max(...values);
    grid.push(values);
    peaks.push(peak);
    heights.push(yFirst+dy*values.indexOf(peak));
  }
  const all=grid.flat(), sorted=sort(peaks);
  const sy=mean(heights), sd=Math.sqrt(mean(heights.map(y=>(y-sy)**2)));
  return {grid,peaks,heights,spread:sd,low:sorted[2],median:median(peaks),
    high:sorted.at(-3),positive:mean(all.map(v=>Math.max(0,v)))};
}

function pattern(grid,top) {
  const n=grid.length,h=grid[0].length;
  const peaks=grid.map(col=>Math.max(0,...col));
  const height=grid.map((col,i)=>col.indexOf(peaks[i]));
  const p90=sort(peaks)[Math.ceil(.9*n)-1];
  let longest=0,best=0;
  for(let y=0;y<h;y++) {
    let length=0,mass=0;
    for(let i=0;i<n;i++) {
      length=grid[i][y]>=.5*p90 && p90>0?length+1:0;
      longest=Math.max(length,longest);
      if([y,y+1].includes(height[i]))mass+=peaks[i];
    }
    best=Math.max(mass,best);
  }
  return {p90,runPx:8*longest,peakMassTwoRows:best/(n*mean(peaks)||1),
          centres:height.map(i=>i<0?null:top+3+i*6),peaks};
}

function wallProfiles(frame,open,integral) {
  const report={};
  for(const [label,[l,t,r,b]] of Object.entries(windows.wallProfiles)){
    const raw=[],medium=[];
    for(let x=l;x<r;x+=8){
      const col=[],sigma=[];
      for(let y=t;y<b;y+=6){
        const box=[x,y,x+8,y+6];
        col.push(at(frame,box).blocks-at(open,box).blocks);
        const path=integral.profiles[['profile',label,x+4,y+3].join('-')];
        assert(path>=0 && path<=1);
        sigma.push(1-path);
      }
      raw.push(col);medium.push(sigma);
    }
    report[label]={radiance:pattern(raw,t),opacity:pattern(medium,t)};
    // Follow the two bright contours flanking the first lantern. Selected
    // after viewing C's paired crests, before changing their spacing in D.
    if(label==='right')for(const read of Object.values(report[label])){
      const flank=(from,to)=>{
        const start=(from-l)/8,stop=(to-l)/8;
        const v=read.peaks.slice(start,stop),total=v.reduce((a,b)=>a+b,0);
        const y=v.reduce((a,b,i)=>a+b*read.centres[start+i],0);
        return {span:[from,to],meanPeak:mean(v),row:total?y/total:null};
      };
      read.inner=flank(1336,1384);
      read.outer=flank(1432,1480);
    }
  }
  return report;
}

function summarize(key,s) {
  const brief={};
  if(s.hull) brief.hull=[s.hull.mean,s.hull.port,s.hull.starboard,s.hull.both];
  for(const [n,p] of Object.entries(s.stripes)) brief[n]=[p.mean,p.blocks,p.white.n,p.blue.n];
  if(s.areas.opening) {
    for(const n of ['opening','windward','spring','shaft','waterHit'])
      if(s.areas[n]) brief[n]=[s.areas[n].mean,s.areas[n].beam];
  }
  console.log(key,JSON.stringify(brief,(_,v)=>typeof v==='number'?+v.toFixed(5):v));
}

async function main() {
  const [dir,...args]=process.argv.slice(2);
  assert(dir,'Supply the directory with raw EXRs and JSON receipts');
  const save=args.includes('--save');
  const inletOnly=args.includes('--inlet');
  const rpath=args.find(k=>k.startsWith('--rays='))?.slice(7);
  const other=args.find(k=>k.startsWith('--other='))?.slice(8);
  const rays=rpath ? json(rpath):null;
  const mpath=args.find(k=>k.startsWith('--map='))?.slice(6) ??
              (rpath && path.join(path.dirname(rpath),'map.json'));
  const map=save && mpath ? json(mpath):null;
  const names=args.filter(k=>!k.startsWith('--'));
  const tags=(names.length ? names:fs.readdirSync(dir).filter(k=>k.endsWith('.json')).map(k=>k.slice(0,-5)))
        .filter(k=>!inletOnly||k.includes('-inlet-'));
  if(save) {
    const expected=require('./cases.cjs').filter(k=>!inletOnly||k.includes('-inlet-'));
    if(inletOnly){
      const live=path.join(__dirname,'metrics.json');
      assert(!fs.existsSync(live)||json(live).stage==='inlet','Preserve the complete archive');
    }
    assert.deepEqual(tags.slice().sort(),expected.map(k=>k+'-24').sort(),
                     'Use the full matched series to replace the archive');
    assert(rays && rays.hostLock===sha('lock.json'));
    assert.equal(rays.integrals.wind.source,sha('../wind.py'));
    assert(other && rays.integrals.wall.source===sha('../wall.py'));
    assert.equal(map.source['wind.py'],rays.integrals.wind.source);
    assert.equal(map.source['wall.py'],rays.integrals.wall.source);
    assert.equal(map.source['check_wall.py'],sha('check_wall.py'));
  }
  const data={frames:{},profiles:{},switches:{},survival:{}}, full={},floats={};
  if(inletOnly)data.stage='inlet';
  const neighbours={},banks={};
  const index={};
  let reference;
  const jobs=tags.map(id=>[id,dir]);
  if(other)for(const id of require('./cases.cjs').filter(s=>s.includes('-wind-inlet-')))
    jobs.push([id+'-24',other]);
  for(const [id,folder] of jobs) {
    const f=load(folder,id);
    reference ??= f.meta;
    for(const k of ['device','version','samples','volumeBounces','ev','indirectClamp'])
      assert.deepEqual(f.meta[k],reference[k],'Check '+k);
    if(save && f.meta.slot==='wind')assert.equal(f.meta.variant,rays.integrals[f.meta.state].source);
    if(f.meta.slot==='wind' && (f.meta.crop!=='inlet'||inletOnly && folder===dir)){
      data.selected??=f.meta.state;
      assert.equal(data.selected,f.meta.state);
    }
    neighbours[f.meta.mood]??=f.meta.neighbours;
    banks[f.meta.state]??=f.meta.banks;
    assert.equal(f.meta.neighbours,neighbours[f.meta.mood],'Neighbour assembly changed for '+id);
    assert.equal(f.meta.banks,banks[f.meta.state],'T1 geometry changed for '+id);
    const record=inspect(f,rays?.mask,rays?.receiverMasks);
    record.display=await display(f,f.png);
    if(args.includes('--float')) exportLinear(folder,f);
    const print=path.join(folder,'linear',id+'.png');
    if(fs.existsSync(print))record.rawAgX=await display(f,print);
    assert(!data.frames[f.key]);
    data.frames[f.key]=record;
    if(f.meta.crop==='inlet') full[f.key]=f;
    if(['inlet','scope','float'].includes(f.meta.crop)) floats[f.key]=f;
    if(save) {
      const folder=path.join(__dirname,'plates');
      fs.mkdirSync(folder,{recursive:true});
      const file=path.join(folder,f.key+'.webp');
      const info=await sharp(f.png).webp({lossless:true,effort:4}).toFile(file);
      assert.deepEqual([info.width,info.height],f.meta.size);
      assert.deepEqual(await display(f,file),record.display);
      record.plateHash=digest(file);
      if(['float','scope'].includes(f.meta.crop)) {
        assert(record.rawAgX,'Run --float then print_raw.py before saving marker pairs');
        const dst=path.join(folder,'raw',f.key+'.webp');
        fs.mkdirSync(path.dirname(dst),{recursive:true});
        await sharp(print).webp({lossless:true,effort:4}).toFile(dst);
        assert.deepEqual(await display(f,dst),record.rawAgX);
        record.rawHash=digest(dst);
      }
      const {areas,stripes,hull}=record;
      const {rect}=f.meta;
      const far=stripes.far;
      index[f.key]={rect,
        hull:hull?.both,edge:record.rockEdge?.weber,opening:areas.opening?.mean,water:areas.waterHit?.mean,shaft:areas.shaft?.mean,
        far:far&&[far.mean,far.blocks,far.white.box,far.blue.box],
        beamBands:far&&[far.white.beam,far.blue.beam],
        code:record.display.far?.mean,raw:record.rawAgX?.far?.mean};
    }
    summarize(f.key,record);
  }
  if(rays) for(const [key,f] of Object.entries(floats)) {
    const clear=floats[key.replace(/-(original|wind|wall)-/,'-open-')];
    if(!clear || clear===f || f.meta.variant!==rays.integrals[f.meta.state].source) continue;
    data.survival[key]=survival(f,clear,rays);
  }
  for(const [key,f] of Object.entries(full)) {
    const clear=full[key.replace(/-(original|wind|wall)-/,'-open-')];
    if(clear && clear!==f) {
      data.profiles[key]=profile(f,clear);
      const field=rays?.integrals[f.meta.state];
      if(field?.profiles && field.source===f.meta.variant)
        data.profiles[key].walls=wallProfiles(f,clear,field);
    }
    const off=full[key.replace('-on-','-off-')];
    if(off && off!==f) {
      assert.deepEqual({...off.meta.lights,Beam:true},f.meta.lights);
      assert.equal(off.meta.lights.Beam,false);
      data.switches[key]=difference(f,off,['beamPupil','shaft','warmThrow','darkAir','waterAxis','waterHit','darkWater','outerWater','windward','lowerHook',
        'throughGate','pierShadow','nearBlue','nearPupil','farPupil','port','starboard'],rays?.receiverMasks);
      console.log(key,'Beam',JSON.stringify(data.switches[key],round));
    }
  }
  if(save) {
    assert.equal(Object.keys(data.frames).length,inletOnly?18:50);
    data.source=Object.fromEntries(['../module.py','../wind.py','../wall.py','harbour.py','lock.json','cases.cjs',
        'meter.cjs','pathcheck.py','windows.json','print_raw.py','check_wall.py','check_wind.py',
        'context.cjs','context.json','glint.cjs'].map(k=>[k,sha(k)]));
    fs.writeFileSync(path.join(__dirname,'map.json'),JSON.stringify(map,null,2)+'\n');
    data.source['map.json']=sha('map.json');
    fs.writeFileSync(path.join(__dirname,'rays.json'),JSON.stringify(rays,round,2)+'\n');
    data.source['rays.json']=sha('rays.json');
    const sheet=path.join(__dirname,'readings.js');
    fs.writeFileSync(sheet,'const readings = '+JSON.stringify({index,areas:windows.areas,selected:data.selected,stage:data.stage},round)+';\n');
    data.source['readings.js']=sha('readings.js');
    fs.writeFileSync(path.join(__dirname,'metrics.json'),JSON.stringify(data,round,2)+'\n');
  }
}
if(require.main===module) main().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={load,inspect,profile,at,stripes,reduce4,difference,display,survival,wallProfiles};
