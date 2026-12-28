'use strict';
// node scenes/tide_gate/signal/globe/measure.cjs [cache] [--archive]
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {defaultRoot,open,json,digest,round,luma,diff,mean,quantile,circle,isInside,sharp}=require('./frames.cjs');
const root=path.resolve(process.argv.slice(2).find(arg=>arg!=='--archive')||defaultRoot);
const output=path.join(__dirname,'..','plates');
const archive=process.argv.includes('--archive');
const cache=dir=>path.join(root,dir);
const data=name=>json(cache('rays/'+name+'.json'));
const key=([x,y])=>2048*y+x;
const perc=(a,p)=>quantile(a,p);
const meanRGB=rows=>[0,1,2].map(c=>mean(rows.map(v=>v[c])));

function intersect(first,second) {
  const b=new Set(second.map(key));
  return first.filter(p=>b.has(key(p)));
}
function erode(points,margin=1) {
  const b=new Set(points.map(key)), test=circle(.5,.5,margin+.48);
  return points.filter(([x,y])=>test.every(([i,j])=>b.has(key([x+i,y+j]))));
}
function compact(m) {
  const receipt=path.join(m.folder,m.tag+'.json');
  return {seed:m.rec.seed,samples:m.rec.samples,box:m.box,gain:m.rec.gain,receipt:digest(receipt),
          mode:m.rec.lights,peakStar:m.peak,worker:m.rec.worker,naturalResidual:m.naturalResidual,
          change:m.rec.changes,files:m.rec.files,wallIncludingQueue:m.rec.wallIncludingQueue};
}
function reference(rec) {
  const {fixture,view,camera,version,exposure,samples,volumeBounces,clampIndirect,
      sensor,objects,faces,lightgroups}=rec;
  assert.equal(objects,230);
  assert.equal(faces,684770);
  return {fixture,view,camera,version,exposure,samples,volumeBounces,clampIndirect,
      sensor,baseObjects:objects,baseFaces:faces,lightgroups};
}
function region(f,pixels) {
  return {n:pixels.length,printRGB:meanRGB(pixels.map(f.print)),combined:f.average('combined',pixels),
          star:f.average('star',pixels),natural:f.average('sky',pixels)};
}
// Keep the samples needed to audit the paired blue gains without full EXRs.
function samples(ray) {
  const targets={outside:{pixels:ray.masks.sky}};
  for(const [name,r] of Object.entries(ray.receivers)) {
    const core=new Set(r.core.map(key));
    targets[name]={pixels:r.pixels,core:r.pixels.map((p,i)=>core.has(key(p))?i:-1).filter(i=>i>=0)};
  }
  return {parent:[2048,1152],coordinates:'Zero-based pixel indices, origin upper left',
    channels:['Combined on B','Combined off B','Star on B'],targets,readings:{}};
}
function recordSamples(book,lit,dark,tag) {
  const site=book.readings[tag]={};
  for(const [name,{pixels}] of Object.entries(book.targets))
    site[name]=[lit,dark,lit].map((f,i)=>pixels.map(p=>f.linear(i===2?'star':'combined',p)[2]));
}
function stats(f,pixels) {
  const rgb=pixels.map(f.print), y=rgb.map(luma);
  const meanBlue=mean(rgb.map(([r,g,b])=>b-r));
  const white=rgb.filter(c=>Math.min(...c)>=210).length;
  return {n:pixels.length,meanRGB:meanRGB(rgb),blueMinusRed:meanBlue,
          Y10:perc(y,.1),Y50:perc(y,.5),Y90:perc(y,.9),whiteFraction:white/pixels.length};
}
function colour(f,ray,common) {
  const footprint=erode(ray.masks.stone);
  if(!footprint.every(p=>isInside(f.box,p))) return undefined;
  const centre=circle(457.55,375.86,10.5);
  const faces={};
  for(const [name,pts] of Object.entries(ray.facets)) {
    const ids=erode(pts);
    if(ids.length>24) faces[name]=stats(f,ids);
  }
  const d=faces.Ice.Y50-faces.Deep.Y50;
  // Screen-scale proxy. Average blocks of 2x2 at nominal 1024 px reading width.
  // Count each complete block once, using only the common, eroded footprint.
  const neutral=[],blue=[];
  const spokes=Array.from({length:8},()=>[]);
  const set=new Set(common.map(key));
  for (const [x,y] of common) {
    if (x%2||y%2) continue;
    const px=[[x,y],[x+1,y],[x,y+1],[x+1,y+1]];
    if(!px.every(p=>set.has(key(p)))) continue;
    const rgb=meanRGB(px.map(f.print));
    blue.push(rgb[2]-rgb[0]);
    neutral.push(+(Math.min(...rgb)>=210));
    const u=x+1-457.55,z=375.86-y-1;
    if(Math.hypot(u,z)>=35) {
      const octant=(8+Math.round(4*Math.atan2(z,u)/Math.PI))%8;
      spokes[octant].push(rgb[2]-rgb[0]);
    }
  }
  assert(spokes.every(a=>a.length>=10));
  return {footprintPixels:ray.masks.stone.length,body:stats(f,footprint),
          common:stats(f,common),core:stats(f,centre),faces,iceDeepY:d,
          halfSize:{blocks:blue.length,blueMinusRed:mean(blue),whiteFraction:mean(neutral),
            outerOctants:spokes.map(a=>({n:a.length,blueMinusRed:mean(a)}))}};
}
function meter(f,ray,common) {
  const {near,far}=ray.receivers;
  const masks={near:near.pixels,far:far.pixels,gilt:ray.masks.gilt,
               hoop:ray.masks.hoop,outside:ray.masks.sky,
               warm:circle(395,508,6),glint:circle(387,282,3)};
  const rows={};
  for(const [k,pixels] of Object.entries(masks)) {
    if(pixels.every(p=>isInside(f.box,p))) rows[k]=region(f,pixels);
  }
  return {regions:rows,colour:colour(f,ray,common)};
}

function checkPair(a,b) {
  for(const k of ['mood','seed','exposure','samples','version','device','clampIndirect',
                  'volumeBounces','camera','sensor','source','natural','lightgroups']) assert.deepEqual(a.rec[k],b.rec[k],k);
  for(const k in a.rec.lights) if(k!=='Star') assert.equal(a.rec.lights[k],b.rec.lights[k],k);
  for(const k in a.rec.parts) if(k!=='signal') assert.deepEqual(a.rec.parts[k],b.rec.parts[k],k);
}
function pair(on,off,ray) {
  checkPair(on,off);
  assert(on.peak>0 && off.peak===0);
  assert.deepEqual(on.box,off.box);
  const rows={};
  for (const [k,pixels] of Object.entries({near:ray.receivers.near.pixels,far:ray.receivers.far.pixels,
       gilt:ray.masks.gilt,hoop:ray.masks.hoop,outside:ray.masks.sky,
       warm:circle(395,508,6),glint:circle(387,282,3)})) {
    if(!pixels.every(p=>isInside(on.box,p))) continue;
    const lit=region(on,pixels), cold=region(off,pixels);
    const delta=diff(lit.combined,cold.combined);
    const values=pixels.map(p=>on.linear('combined',p)[2]-off.linear('combined',p)[2]);
    rows[k]={delta,deltaY:luma(delta),star:lit.star,otherChange:diff(delta,lit.star),
        codeChange:diff(lit.printRGB,cold.printRGB),
        offNatural:cold.natural,positiveFraction:mean(values.map(x=>+(x>0))),
        pixelB10:perc(values,.1),pixelB90:perc(values,.9)};
  }
  return {regions:rows,blueRatio:rows.near.delta[2]/rows.far.delta[2],
          sourceRatio:rows.near.star[2]/rows.far.star[2]};
}

function spots(lit,ink,ray) {
  checkPair(lit,ink);
  const results={};
  const field=[];
  // Fractional change in the raw image. Keep even negative excursions in
  // the data. The graph displays the physical 0..1 interval.
  for(let j=362;j<398;j++) {
    const row=[];
    for(let i=304;i<378;i++) {
      const p=[i,j],a=luma(lit.linear('combined',p));
      row.push(a>0?1-luma(ink.linear('combined',p))/a:0);
    }
    field.push(row);
  }
  fs.writeFileSync(cache(ink.tag+'-map.json'),JSON.stringify(field,round));
  for(const [label,{pixel,pixels,core}] of Object.entries(ray.receivers)) {
    const control=region(ink,core), open=region(lit,core);
    const inside=new Set(pixels.map(key));
    function threshold(loss) {
      let union=inside.size,meet=0;
      const detected=[];
      for (const p of circle(...pixel,12.5)) {
        const initial=luma(lit.linear('combined',p));
        const dark=luma(ink.linear('combined',p));
        if(initial>0 && dark<(1-loss)*initial) {
          detected.push(p);
          if(inside.has(key(p))) ++meet;
          else ++union;
        }
      }
      const centre=[0,1].map(q=>mean(detected.map(x=>x[q]+.5)));
      const shift=Math.hypot(...diff(centre,pixel));
      return {loss,observed:centre,centroidErrorPx:shift,overlap:meet/union,nMarked:detected.length};
    }
    results[label]={predicted:pixel,...threshold(.5),sensitivity:[threshold(.3),threshold(.7)],
       nPredicted:pixels.length,coreN:core.length,
       rawB:open.combined[2],blockedB:control.combined[2],
       starBlue:open.star[2],blockedStarBlue:control.star[2],
       suppressed:1-control.star[2]/open.star[2]};
  }
  return results;
}

function metals(lit,black,ray) {
  checkPair(lit,black);
  const result={};
  for(const [name,ids] of Object.entries({near:ray.receivers.near.pixels,far:ray.receivers.far.pixels,
      gilt:ray.masks.gilt,hoop:ray.masks.hoop,warm:circle(395,508,6),glint:circle(387,282,3),
      outside:ray.masks.sky})) {
    const a=region(lit,ids), b=region(black,ids);
    result[name]={n:ids.length,open:a,black:b,starBlueDifference:a.star[2]-b.star[2],
                 naturalYDifference:luma(diff(a.natural,b.natural))};
  }
  return result;
}

function conciseSurvey(a) {
  const ranges=(ids)=>({pixels:ids.length,x:[Math.min(...ids.map(p=>p[0])),Math.max(...ids.map(p=>p[0]))],
      y:[Math.min(...ids.map(p=>p[1])),Math.max(...ids.map(p=>p[1]))]});
  const result={geometry:a.geometry,spots:a.spots,poles:a.poles,aperture:a.aperture,receivers:{},masks:{}};
  for(const [k,{core,pixels,...details}] of Object.entries(a.receivers))
    result.receivers[k]={...details,aperture:ranges(pixels),core:ranges(core)};
  for(const [k,ids] of Object.entries(a.masks)) result.masks[k]=ranges(ids);
  return result;
}

async function otherCircuits(evidence,ray,common,book) {
  // Repeat the same physical pair with the seven other circuits extinguished.
  const remaining={};
  for(const [mood,kind] of [['night','dark'],['night','alone'],['dawn','dark'],['night','slate']]) {
    const tag=mood+'-old-'+(kind==='dark'?'off':'on')+'-1';
    const dir=cache('circuits/'+kind);
    if(!fs.existsSync(path.join(dir,tag+'.json'))) continue;
    const f=await open(dir,tag);
    assert.deepEqual(reference(f.rec),evidence.held);
    assert.deepEqual(f.rec.natural,evidence.natural[mood]);
    assert.deepEqual(f.rec.device,evidence.audit.device);
    assert.equal(f.rec.circuitTest,kind);
    assert.equal(f.rec.circuitWorker,digest(path.join(__dirname,'circuits.py')));
    assert.equal(f.rec.parts.fluids.pilot,kind==='slate');
    for(const [key,on] of Object.entries(f.rec.lights))
      assert.equal(on,kind==='slate'||(kind==='alone'&&key==='Star'));
    const name=tag+'-'+kind;
    const frame={...compact(f),...meter(f,ray,common),worker:{...f.rec.worker,'circuits.py':f.rec.circuitWorker}};
    evidence.circuits[name]=frame;
    if(kind==='dark') remaining[mood]=f;
    if(kind==='alone') {
      evidence.isolated=pair(f,remaining[mood],ray);
      recordSamples(book,f,remaining[mood],name);
    }
    if(kind==='slate') {
      checkPair(await open(cache('frames'),tag),f);
      assert.deepEqual(f.rec.ivory,[0,0,0]);
      frame.formerIvory=f.rec.formerIvory;
      frame.ivory=f.rec.ivory;
    }
    if(archive) {
      const filename='globe-'+name+'.webp',file=path.join(output,filename);
      await sharp(path.join(dir,tag+'.png')).removeAlpha().webp({lossless:true}).toFile(file);
      evidence.plates['plates/'+filename]=digest(file);
    }
    console.log(name,'warm red',frame.regions.warm.combined[0].toFixed(4),
       'hoop red',frame.regions.glint.combined[0].toFixed(4));
  }
}

async function main() {
  const survey={old:data('old'),prism:data('prism')};
  const book=samples(survey.old);
  assert.deepEqual(book,samples(survey.prism));
  const common=erode(intersect(survey.old.masks.stone,survey.prism.masks.stone));
  const evidence={revision:digest(path.join(__dirname,'lock.json')),audit:data('audit'),natural:{},
    ideal:require('./sphere.cjs').targets(),
    survey:{old:conciseSurvey(survey.old),prism:conciseSurvey(survey.prism)},
    frames:{},pairs:{},diagnostics:{},circuits:{},plates:{}};
  const transfer={old:data('old-uv'),prism:data('prism-uv')};
  assert.deepEqual(transfer.old.data,transfer.prism.data);
  for(const name of ['old','prism']) {
    const subjects=[name+'.json',name+'-uv.json',...['normal','tilt','day','dawn'].map(k=>name+'/'+k+'.npy')];
    evidence.survey[name].cache=Object.fromEntries(subjects.map(p=>[p,digest(cache('rays/'+p))]));
  }
  const tags=fs.readdirSync(cache('frames')).filter(f=>f.endsWith('.json')).map(f=>f.slice(0,-5));
  const keep=new Set(tags);
  for(const tag of tags.sort()) {
    const f=await open(cache('frames'),tag);
    const [mood,cut,mode,index,intervention]=tag.split('-');
    evidence.held??=reference(f.rec);
    assert.deepEqual(evidence.held,reference(f.rec),tag);
    evidence.natural[mood]??=f.rec.natural;
    assert.deepEqual(evidence.natural[mood],f.rec.natural,mood);
    const ray=cut==='prism'?survey.prism:survey.old;
    const item=evidence.frames[tag]={...compact(f),...meter(f,ray,common)};
    assert.deepEqual(evidence.audit.device,f.rec.device);
    if(!intervention && mode==='on') {
      const off=tag.replace('-on-','-off-');
      if(keep.has(off)) {
        const dark=await open(cache('frames'),off);
        const difference=pair(f,dark,ray);
        recordSamples(book,f,dark,tag);
        evidence.pairs[tag]=difference;
      }
    }
    if(intervention) {
      const openTag=tag.split('-').slice(0,4).join('-');
      const reference=await open(cache('frames'),openTag);
      evidence.diagnostics[tag]=intervention==='ink'?spots(reference,f,ray):metals(reference,f,ray);
      if(intervention==='ink') book.registration={corner:[304,362],loss:json(cache(tag+'-map.json'))};
    }
    if(archive && index==='1') {
      const filename='globe-'+tag+'.webp';
      const file=path.join(output,filename);
      await sharp(cache('frames/'+tag+'.png')).removeAlpha().webp({lossless:true}).toFile(file);
      evidence.plates['plates/'+filename]=digest(file);
    }
    const {colour:c,regions:r}=item;
    console.log(tag, 'stone',c?.footprintPixels,'B-R',c?.common.blueMinusRed.toFixed(1),
        'white', c?.common.whiteFraction.toFixed(3),'Y split',c?.iceDeepY.toFixed(1),
        'near/far B',r.near.star[2].toFixed(4),r.far.star[2].toFixed(4));
  }
  await otherCircuits(evidence,survey.old,common,book);
  const dest=archive?__dirname:root;
  fs.writeFileSync(path.join(dest,'sites.json'),JSON.stringify(book,round)+'\n');
  fs.writeFileSync(path.join(dest,'transfer.json'),JSON.stringify(transfer,null,2)+'\n');
  fs.writeFileSync(path.join(dest,'readings.json'),JSON.stringify(evidence,round,2)+'\n');
  console.log('Recorded',tags.length,'windows.',Object.keys(evidence.pairs).length,'pairs.');
  console.log(JSON.stringify(evidence.diagnostics,round,2));
}
main().catch(e=>{console.error(e);process.exitCode=1;});
