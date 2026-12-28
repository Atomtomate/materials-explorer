'use strict';
// A display-edge statistic and a separate measurement of delivered light.
const fs=require('node:fs');
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const {json,digest,sharp,mean,quantile,circle,luma,diff}=require('../globe/frames.cjs');
const {read}=require('../../../trial/surfaces.cjs');
const lock=require('./lock.json');
const {distance}=require('./colour.cjs');
const linear=([x,y])=>1024*y+x;
const xy=id=>[id%1024,Math.floor(id/1024)];
const centres=circle(457.55/2,375.86/2,5.25);
const WIDTH=192,HEIGHT=162,LEFT=128,TOP=108;
const offset=([x,y])=>{
  assert(x>=LEFT&&x<LEFT+WIDTH&&y>=TOP&&y<TOP+HEIGHT);
  return x-LEFT+WIDTH*(y-TOP);
};
function profile(stone,scale,dx,dy) {
  const count=new Map(),edges=[];
  for(const id of stone) {
    const cell=linear(xy(id).map((v,i)=>Math.floor((v-(i===0?dx:dy))/scale)));
    count.set(cell,1+(count.get(cell)||0));
  }
  const cover=new Set([...count.keys()].filter(k=>2*count.get(k)>=scale*scale));
  for(const id of cover) {
    const [x,y]=xy(id);
    const u=(x+.5)*scale+dx-457.55/2,v=375.86/2-(y+.5)*scale-dy;
    const sector=(8+Math.round(Math.atan2(v,u)*4/Math.PI))%8;
    const tip=Math.hypot(u,v)>=(sector%2?25:30);
    for(const delta of [-1,1,-1024,1024]) {
      if(!cover.has(id+delta)) edges.push([id,id+delta,sector,tip]);
    }
  }
  return edges;
}
function stats(rows) {
  if(!rows.length) return null;
  const abs=rows.map(x=>Math.abs(x.Y));
  const dist=rows.map(x=>x.distance);
  const ok=rows.map(k=>k.ok.delta);
  return {n:rows.length,median:quantile(dist,.5),p10:quantile(dist,.1),
      oklab:{median:quantile(ok,.5),p10:quantile(ok,.1),lightness:quantile(rows.map(k=>k.ok.light),.5),
             chromatic:quantile(rows.map(k=>k.ok.ab),.5)},
      weak:[10,15,20].map(t=>dist.filter(d=>d<t).length),
      lumaSplit:quantile(abs,.5),signedY:mean(rows.map(x=>x.Y)),
      signedBlue:mean(rows.map(x=>x.blue))};
}
function appearance(rgb,mask,phase=false) {
  const report={};
  const get=([x,y])=>{
    const i=3*offset([x,y]);
    return [rgb[i],rgb[i+1],rgb[i+2]];
  };
  function crossings(scale,dx,dy) {
    const edges=profile(mask.stone,scale,dx,dy);
    const map=new Map();
    function average(cell) {
      if(!map.has(cell)) {
        const [x,y]=xy(cell),s=[0,0,0];
        for(let i=0;i<scale;i++)for(let j=0;j<scale;j++) {
          const pixel=get([x*scale+i+dx,y*scale+j+dy]);
          for(let k=0;k<3;k++)s[k]+=pixel[k]/(scale*scale);
        }
        map.set(cell,s);
      }
      return map.get(cell);
    }
    return edges.map(([a,b,sector,tip])=>{
      const v=diff(average(a),average(b));
      return {id:a,sector,tip,Y:luma(v),distance:Math.hypot(...v),blue:v[2]-v[0],
              ok:distance(average(a),average(b))};
    });
  }
  for(const scale of [1,2,4]) {
    const rows=crossings(scale,0,0);
    report[1024/scale]={edge:stats(rows),tips:stats(rows.filter(r=>r.tip)),
        segments:Array.from({length:8},(_,i)=>stats(rows.filter(r=>r.sector===i)))};
    if(phase&&scale>1) {
      const trials=report[1024/scale].origins=[];
      for(let dx=0;dx<scale;dx++) for(let dy=0;dy<scale;dy++) {
        const q=stats(dx||dy?crossings(scale,dx,dy):rows);
        trials.push({dx,dy,n:q.n,weak:q.weak[1],rgb:q.median,ok:q.oklab.median,p10:q.oklab.p10});
      }
    }
    if(scale===1) {
      const rim=new Set(mask.girdle);
      report.girdle=stats(rows.filter(r=>rim.has(r.id)));
      report.insideCentres=(new Set(rows.map(r=>r.id))).size;
    }
  }
  for(const [name,ids] of Object.entries({core:centres,near:mask.near,far:mask.far})) {
    const pixels=ids.map(get);
    report[name]={Y:mean(pixels.map(luma)),BminusR:mean(pixels.map(([r,g,b])=>b-r)),
      pale:pixels.filter(t=>Math.min(...t)>=210).length,n:ids.length};
  }
  return report;
}
function readings(folder,tag,rec,sites) {
  const groups={},zero=[],starBlue={};
  for(const name of ['Combined',...rec.lightgroups]) {
    const file=tag+(name==='Combined'?'':'-'+name)+'.exr';
    assert.equal(digest(join(folder,file)),rec.files[file]);
    const image=read(join(folder,file),WIDTH,HEIGHT);
    const channels=['R','G','B'].map(c=>image['Linear.'+c]);
    assert(channels.every(a=>a.every(Number.isFinite)));
    const isZero=channels.every(a=>a.every(x=>x===0));
    if(isZero) zero.push(name);
    if(rec.mood==='day'&&name!=='Combined'&&name!=='Natural') assert(isZero);
    if(name==='Star') assert.equal(!isZero,rec.lights.Star);
    groups[name]={};
    if(name==='Star') for(const [k,pixels] of Object.entries(sites))
      starBlue[k]=pixels.map(q=>channels[2][offset(q)]);
    for(const [k,pixels] of Object.entries(sites))
      groups[name][k]=channels.map(plane=>mean(pixels.map(q=>plane[offset(q)])));
  }
  for(const k of Object.keys(sites)) for(let i=0;i<3;i++) {
    const sum=rec.lightgroups.reduce((a,g)=>a+groups[g][k][i],0);
    assert(Math.abs(sum-groups.Combined[k][i])<1e-5);
  }
  return {groups,zero,starBlue};
}
async function pixels(path) {
  return sharp(path).removeAlpha().toColourspace('srgb').raw().toBuffer();
}
async function reference(folder,tag,parent,rec,original,mask,rgb) {
  const sites={near:mask.near,far:mask.far,core:centres};
  const full=await pixels(join(parent,rec.mood+'.png'));
  const check={};
  for(const k of ['Combined','Star']) {
    const key=k==='Combined'?'':'-'+k;
    const file=rec.mood+key+'.exr';
    assert.equal(digest(join(parent,file)),original.files[file]);
    const a=read(join(parent,file),1024,576)['Linear.B'];
    const b=read(join(folder,tag+key+'.exr'),WIDTH,HEIGHT)['Linear.B'];
    check[k]={};
    for(const [name,ids] of Object.entries(sites)) {
      const delta=ids.map(p=>a[linear(p)]-b[offset(p)]);
      check[k][name]={mean:mean(delta),max:Math.max(...delta.map(Math.abs))};
    }
  }
  check.meanPrintDifference=mean(mask.stone.map(i=>mean([0,1,2].map(c=>
      Math.abs(full[3*i+c]-rgb[3*offset(xy(i))+c])))));
  return check;
}
async function run() {
  const args=process.argv.slice(2).filter(t=>t!=='--archive');
  const archive=process.argv.includes('--archive');
  const base='D:/Constellate-render-cache/TideGate/';
  const folder=resolve(args[0]||base+'signal/globe-9');
  const geometry=resolve(args[1]||base+'signal/globe-4/geometry');
  const parent=resolve(args[2]||base+'joint/model-9');
  const dest=archive?__dirname:folder;
  const geo=json(join(geometry,'kite.json')).view;
  const mask={stone:geo.masks.stone.map(linear),girdle:geo.facets.Girdle.map(linear),
              near:geo.marks.near.ids,far:geo.marks.far.ids};
  const rows={mask,frames:{},moods:{},plates:{}};
  const files=fs.readdirSync(folder).filter(n=>/^(day|night|dawn)-.*\.json$/.test(n)).sort();
  assert(files.length>0);
  for(const filename of files) {
    const rec=json(join(folder,filename)),tag=rec.tag,mood=rec.mood;
    const actual=join(parent,mood+'.json'),original=json(actual);
    assert.equal(digest(actual),lock[mood]);
    assert.equal(lock[mood],rec.model);
    assert.deepEqual(rec.size,[WIDTH,HEIGHT]);
    assert.deepEqual(rec.clip,[LEFT,TOP,LEFT+WIDTH,TOP+HEIGHT]);
    for(const key of ['samples','objects','faces','lightgroups','device','version','natural','exposure','camera',
                      'clampIndirect','volumeBounces']) assert.deepEqual(rec[key],original[key]);
    assert.deepEqual(rec.fullSize,original.size);
    for(const k in rec.files) assert.equal(digest(join(folder,k)),rec.files[k]);
    const printed=await pixels(join(folder,tag+'.png'));
    assert.equal(printed.length,3*WIDTH*HEIGHT);
    const result=rows.frames[tag]={seed:rec.seed,shader:rec.shader,lights:rec.lights,view:rec.view,
        receipt:digest(join(folder,filename)),files:rec.files,worker:rec.worker,
        ...readings(folder,tag,rec,{near:mask.near,far:mask.far}),display:appearance(printed,mask,mood==='day')};
    rows.moods[mood]={receipt:lock[mood],key:rec.natural};
    const held=Object.fromEntries(['samples','objects','faces','lightgroups','device','version','exposure',
                          'camera','clampIndirect','volumeBounces','clip'].map(k=>[k,rec[k]]));
    rows.held??=held;
    assert.deepEqual(held,rows.held);
    if(tag===mood+'-base') {
      result.fullCheck=await reference(folder,tag,parent,rec,original,mask,printed);
    }
    if(archive) {
      fs.mkdirSync(join(dest,'plates'),{recursive:true});
      const name='plates/'+tag+'.webp',out=join(dest,name);
      await sharp(printed,{raw:{width:WIDTH,height:HEIGHT,channels:3}}).webp({lossless:true}).toFile(out);
      rows.plates[name]=digest(out);
    }
    const core=result.display[1024],s=core.edge;
    console.log(tag,'edge distance',s.median.toFixed(1),'weak',s.weak,'luma',s.lumaSplit.toFixed(1),
        'half',result.display[512].edge.median.toFixed(1),'star',result.groups.Star.near[2].toFixed(5),
        result.groups.Star.far[2].toFixed(5));
  }
  const state=join(folder,'switches.json');
  if(fs.existsSync(state)) rows.cases=json(state);
  const builders=join(folder,'builders.json');
  if(archive) assert(fs.existsSync(builders),'Run edge.check first');
  if(fs.existsSync(builders)) rows.builders=json(builders);
  fs.writeFileSync(join(dest,'readings.json'),JSON.stringify(rows,null,2)+'\n');
}
module.exports={appearance,pixels};
if(require.main===module) run().catch(e=>{console.error(e);process.exitCode=1;});
