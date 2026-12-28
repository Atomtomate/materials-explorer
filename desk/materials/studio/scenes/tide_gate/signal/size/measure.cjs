'use strict';
// node scenes/tide_gate/signal/size/measure.cjs [cache] [--archive]
const fs=require('node:fs');
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const {open,mean,json,round,digest,diff,luma,quantile,circle,sharp}=require('../globe/frames.cjs');
const {read}=require('../../../trial/surfaces.cjs');
const dflt='D:/Constellate-render-cache/TideGate/signal/globe-4';
const root=resolve(process.argv.slice(2).find(p=>p!=='--archive')||dflt);
const archive=process.argv.includes('--archive');
const path=p=>join(root,p), shots=path('frames');
const fixture={name:'model-4',lock:require('./lock.json'),parent:[1024,576],objects:249};
const load=name=>json(path('geometry/'+name+'.json'));
const geo={prism:load('prism'),kite:load('kite')};
const mark=geo.prism.view.marks;
assert.deepEqual(mark,geo.kite.view.marks);
const key=([i,j])=>j*1024+i;
function block(x,y) {
  x=x&~1; y=y&~1;
  return [[x,y],[x+1,y],[x,y+1],[x+1,y+1]];
}
const a=geo.prism.view.masks.stone,b=geo.kite.view.masks.stone;
const p=new Set(a.map(key)), k=new Set(b.map(key));
const extra=b.filter(x=>!p.has(key(x)));
const added=new Set(extra.map(key));
const common=a.filter(([x,y])=>[[x-1,y],[x+1,y],[x,y-1],[x,y+1],[x,y]]
             .every(q=>p.has(key(q))&&k.has(key(q))));
const core=circle(457.55/2,375.86/2,5.25);
const blocks=[...new Set(extra.map(([x,y])=>key(block(x,y)[0])))]
             .map(z=>block(z%1024,Math.floor(z/1024))).filter(q=>q.filter(x=>added.has(key(x))).length>=2);
const groups=Array.from({length:8},()=>[]);
for(const [x,y] of extra) {
  const phi=Math.atan2(375.86/2-y-.5,x+.5-457.55/2);
  groups[(8+Math.round(phi*4/Math.PI))%8].push([x,y]);
}
const adjacency=([i,j])=>[[i-1,j],[i+1,j],[i,j-1],[i,j+1]];
const sharedPixels=tag=>{
  const after=new Set(geo.kite.view.masks[tag].map(key));
  return geo.prism.view.masks[tag].filter(q=>after.has(key(q)));
};
const faceIds={};
for(const [cut,shape] of Object.entries(geo)) {
  const mesh=new Set(shape.view.masks.stone.map(key));
  const inside=q=>adjacency(q).every(p=>mesh.has(key(p)));
  faceIds[cut]=Object.fromEntries(['Ice','Deep'].map(material=>[
    material,shape.view.facets[material].filter(inside)
  ]));
}
const plain=sharedPixels('witness'),uncovered=new Set(plain.map(key));
const ivory=q=>uncovered.has(key(q));
const plainInterior=plain.filter(q=>adjacency(q).every(ivory));
const edges=sharedPixels('rim').flatMap(q=>adjacency(q).filter(ivory).map(p=>[p,q]));
function surfaces(f) {
  const axes=faceIds[f.tag.split('-')[1]==='prism'?'prism':'kite'];
  const ice=appearance(axes.Ice.map(f.print)),deep=appearance(axes.Deep.map(f.print));
  const rgb=plainInterior.map(f.print),codes=rgb.map(luma);
  const relief=edges.map(([p,q])=>Math.abs(luma(f.print(p))-luma(f.print(q))));
  const scale={pixels:plainInterior.length,edges:edges.length,median:quantile(codes,.5),
      span:quantile(codes,.9)-quantile(codes,.1),bright:mean(rgb.map(v=>+(Math.min(...v)>=210))),
      medianEdge:quantile(relief,.5),meanEdge:mean(relief)};
  return {ice,deep,split:ice.medianY-deep.medianY,scale};
}
function inputBudget() {
  const trial=geo.kite.budget,ref=geo.prism.budget;
  const outward=[0,1,2].map(c=>Object.entries(trial.faces).reduce((sum,[name,v])=>
      sum+Math.PI*1e-6*v.areaMm2*ref.faces[name].radiance*v.rgb[c],0));
  return {outward,ratio:outward.map((v,i)=>v/ref.total[i])};
}
function appearance(rgb) {
  const values=rgb.map(([r,g,b])=>b-r);
  return {n:rgb.length,blueMinusRed:mean(values),medianY:quantile(rgb.map(luma),.5),
          pale:mean(rgb.map(x=>+(Math.min(...x)>=210)))};
}
const averageRGB=a=>[0,1,2].map(c=>mean(a.map(rgb=>rgb[c])));
function print(f) {
  const at=x=>appearance(x.map(f.print));
  return {common:at(common),core:at(core),added:at(extra),sectors:groups.map(at),surfaces:surfaces(f),
      halfWidth:appearance(blocks.map(q=>averageRGB(q.map(f.print))))};
}
function region(f,ids) {
  return {pixels:ids.length,printRGB:averageRGB(ids.map(f.print)),combined:f.average('combined',ids),star:f.average('star',ids),
          natural:f.average('sky',ids)};
}
function reduce(f) {
  const r=f.rec;
  assert.equal(r.revision,digest(join(__dirname,'lock.json')));
  assert.equal(r.parts.glass.startPolarDeg,55);
  assert.equal(r.faces,796120);
  assert.equal(r.samples,36);
  assert.equal(r.seed,f.tag.split('-')[3]==='1'?1827:7643);
  assert.equal(r.clampIndirect,36);
  assert.deepEqual(f.box,[84,44,288,288]);
  const meters={near:region(f,mark.near.ids),far:region(f,mark.far.ids),
                outside:region(f,geo.prism.view.masks.outside)};
  const dayGroups={};
  if(r.mood==='day') for(const light of r.lightgroups.slice(1)) {
    const data=read(join(shots,f.tag+'-'+light+'.exr'),288,288);
    for(const c of ['R','G','B']) assert(data['Linear.'+c].every(x=>x===0));
    dayGroups[light]=0;
  }
  return {gain:r.gain,seed:r.seed,samples:r.samples,box:f.box,mode:r.lights,
      emission:r.treatment,opaque:r.opaque,meters,print:print(f),peakStar:f.peak,
      dayGroups,worker:r.worker,files:r.files,receipt:digest(join(shots,f.tag+'.json')),
      wallIncludingQueue:r.wallIncludingQueue};
}
function difference(a,b) {
  const out={};
  for(const name of Object.keys(a.meters)) {
    const on=a.meters[name],off=b.meters[name];
    const delta=diff(on.combined,off.combined);
    const change=diff(a.samples[name].combined,b.samples[name].combined);
    out[name]={delta,deltaY:luma(delta),star:on.star,otherChange:diff(delta,on.star),
        codeChange:diff(on.printRGB,off.printRGB),
        positive:change.filter(x=>x>0).length,n:change.length,
        p10:quantile(change,.1),p90:quantile(change,.9)};
  }
  return out;
}
function opacity(orig,ctrl) {
  const compare=ids=>{
    const d=ids.map(t=>mean(diff(orig.print(t),ctrl.print(t)).map(Math.abs)));
    const blue=ids.map(t=>orig.print(t)[2]-ctrl.print(t)[2]);
    return {n:ids.length,meanAbsoluteCode:mean(d),p90:quantile(d,.9),meanBlueDifference:mean(blue)};
  };
  return {core:compare(core),common:compare(common),added:compare(extra),entire:compare(b)};
}
function brief(row) {
  const {hardware,budget,report,view}=row;
  const {counts,gaps,marks,fractionOpen,slide}=view;
  const ids=view.masks.stone;
  function extent(c) {
    const z=ids.map(q=>q[c]);
    return Math.max(...z)-Math.min(...z)+1;
  }
  return {hardware,budget,report,view:{counts,gaps,marks,fractionOpen,slide,span:[extent(0),extent(1)],
          outside:view.masks.outside.length,stone:ids.length}};
}
async function contact(cut) {
  // Native pixel scale, four independent exposures, no resizing or overlays.
  const body=cut==='balance'?'kite':cut;
  const tags=['day-'+body+'-day-1','dawn-'+cut+'-on-1','night-'+body+'-off-1','night-'+cut+'-on-1'];
  const file='plates/size-'+cut+'.webp', dest=join(__dirname,'..',file);
  const items=tags.map((id,i)=>({
    input:join(__dirname,'plates',id+'.webp'),left:i%2*288,top:Math.floor(i/2)*288
  }));
  await sharp({create:{width:576,height:576,channels:3,background:'#000'}})
      .composite(items).removeAlpha().webp({lossless:true}).toFile(dest);
  return [file,{tags,sha256:digest(dest)}];
}
async function main() {
  const tags=fs.readdirSync(shots).filter(n=>n.endsWith('.json')).map(n=>n.slice(0,-5)).sort();
  const hidden={};
  const ends=new Set(geo.kite.view.masks.attachments.map(key));
  for(const name of ['rim','witness']) {
    const orig=geo.prism.view.masks[name];
    hidden[name]={stone:orig.filter(x=>k.has(key(x))).length,
                  ties:orig.filter(x=>ends.has(key(x))).length,n:orig.length};
  }
  const results={audit:load('audit'),prism:brief(geo.prism),kite:brief(geo.kite),
      hidden,direct:require('./direct.cjs').targets(),unscaled:inputBudget(),
      held:{},moods:{},frames:{},pairs:{},plates:{}};
  const {frames,pairs}=results;
  for(const tag of tags) {
    const f=await open(shots,tag,fixture);
    const {fixture:name,version,camera,fit,fittings,objects,faces,device,seed,samples,exposure,
           clampIndirect,volumeBounces,sensor,lightgroups,revision,mood,natural}=f.rec;
    const held={name,version,camera,fit,fittings,objects,faces,device,samples,exposure,
                clampIndirect,volumeBounces,sensor,lightgroups,revision};
    if(tag===tags[0]) results.held=held;
    assert.deepEqual(results.held,held);
    results.moods[mood]??=natural;
    assert.deepEqual(results.moods[mood],natural);
    assert.deepEqual(device,results.audit.device);
    const item=frames[tag]=reduce(f);
    item.samples={};
    for (const [site,ids] of Object.entries({near:mark.near.ids,far:mark.far.ids,
            outside:geo.prism.view.masks.outside})) {
      item.samples[site]=Object.fromEntries(['combined','star'].map(name=>[name,ids.map(p=>f.linear(name,p)[2])]));
    }
    if(tag.includes('-on-')) {
      const off=tag.replace('-on-','-off-').replace('-balance-','-kite-').replace('-unscaled-','-kite-');
      if(tags.includes(off)) item.physicalOff=off;
    }
    if(tag.endsWith('-opaque')) {
      const orig=await open(shots,tag.replace('-opaque',''),fixture);
      results.opacity=opacity(orig,f);
    }
    if(archive) {
      const out=join(__dirname,'plates');
      fs.mkdirSync(out,{recursive:true});
      const file=join(out,tag+'.webp');
      await sharp(join(shots,tag+'.png')).removeAlpha().webp({lossless:true}).toFile(file);
      results.plates['plates/'+tag+'.webp']=digest(file);
    }
    const v=item.print;
    console.log(tag,'B-R: common, added, half',...[v.common,v.added,v.halfWidth].map(x=>x.blueMinusRed.toFixed(2)),
            'near',item.meters.near.star[2].toFixed(4),'far',item.meters.far.star[2].toFixed(4));
  }
  for(const [tag,f] of Object.entries(frames)) {
    if(f.physicalOff) pairs[tag]=difference(f,frames[f.physicalOff]);
  }
  // Retain full precision for the small radiometric terms.
  const dest=archive?__dirname:root;
  results.exterior=geo.prism.view.masks.outside;
  if(archive) {
    fs.copyFileSync(path('geometry/routes.json'),join(dest,'routes.json'));
    results.sheets=Object.fromEntries(await Promise.all(['prism','kite','balance'].map(contact)));
  }
  fs.writeFileSync(join(dest,'readings.json'),JSON.stringify(results,null,2)+'\n');
  console.log('Projected',results.prism.view.stone,results.kite.view.stone,
        'common',common.length,'added',extra.length,'half blocks',blocks.length);
  console.log(JSON.stringify({pairs,opacity:results.opacity},round,2));
}
main().catch(e=>{console.error(e);process.exitCode=1;});
