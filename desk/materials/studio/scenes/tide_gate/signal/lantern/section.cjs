'use strict';
// node scenes/tide_gate/signal/lantern/section.cjs [lantern] [--archive]
const fs=require('node:fs');
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const {json,digest,sharp,mean,luma}=require('../globe/frames.cjs');
const {pixels}=require('../edge/measure.cjs');
const {light}=require('./measure.cjs');
const {box,gate,decode}=require('./meters.cjs');
const area=[219,176,240,197],clip=area.map(v=>4*v);
const windows=['pin','soft'],seeded=['pin','pin2','soft','soft2'];
const cells=Array.from({length:441},(_,i)=>[219+i%21,176+Math.floor(i/21)]);
const offset=gate(area);
const crop=(a,p)=>[a[3*p],a[3*p+1],a[3*p+2]];
function grid(get,factor) {
  return cells.map(([x,y])=>{
    let total=0;
    for(let i=0;i<factor;i++) for(let j=0;j<factor;j++)
      total+=luma(get([factor*x+i,factor*y+j]));
    return total/(factor*factor);
  });
}
function checks(mask,sites) {
  const ms=decode(sites).masks;
  assert.deepEqual(mask.bounds,area);
  assert.equal(mask.samples,12);
  assert.equal(mask.full.length,252);
  const keys=Object.keys(mask.legend);
  for(const row of mask.full) assert(row.length===252&&[...row].every(k=>keys.includes(k)));
  for(const [x,y] of cells) {
    const key=mask.native[y-176][x-219];
    assert(ms[mask.legend[key]].some(([u,v])=>u===x&&v===y),[x,y].join(','));
  }
}
function footprint(mask,[x,y]) {
  const hits={};
  const u=(x-219)*12,v=(y-176)*12;
  for(let i=0;i<12;i++) for(let j=0;j<12;j++) {
    const label=mask.legend[mask.full[v+j][u+i]];
    hits[label]=(hits[label]||0)+1;
  }
  assert.equal(Object.values(hits).reduce((a,b)=>a+b),144);
  return hits;
}
function summarise(d) {
  const cuts=[[229,179],[229,181],[229,182],[229,183],[229,184],[230,182],[227,183],[229,186]];
  const samples=Object.fromEntries(cuts.map(p=>[p.join(','),footprint(d.mask,p)]));
  const result={samples,frames:{}};
  for(const [k,f] of Object.entries(d.frames)) {
    const summary=result.frames[k]={};
    for(const mode of ['star','print']) {
      const row=f[mode];
      assert(row.length===441&&row.every(Number.isFinite));
      const north=Array.from({length:6},(_,i)=>row[offset([229,181+i])]);
      const points=Object.fromEntries(cuts.map(p=>[p.join(','),row[offset(p)]]));
      const minimumStep=Math.min(...north.slice(1).map((a,i)=>a-north[i]));
      const disk=(a,b)=>row.filter((_,i)=>{
        const [x,y]=cells[i],r=Math.hypot(x+.5-d.tip[0],y+.5-d.tip[1]);
        return r>=a&&r<b;
      });
      const cap=mean(disk(0,3)),rays=mean(disk(3,7));
      summary[mode]={north,minimumStep,points,cap,rays};
    }
  }
  for(const suffix of ['','2','-4x']) {
    const a=d.frames['pin'+suffix],b=d.frames['soft'+suffix];
    const delta=a.print.map((s,i)=>s-b.print[i]);
    const changes={};
    for(const [label,r0,r1] of [['cap',0,3],['rays',3,7],['outer',7,10]]) {
      const ids=cells.map(([x,y],i)=>[i,Math.hypot(x+.5-d.tip[0],y+.5-d.tip[1])])
        .filter(([,r])=>r>=r0&&r<r1).map(([i])=>i);
      const abs=ids.map(i=>Math.abs(delta[i]));
      changes[label]={n:ids.length,mean:mean(ids.map(i=>delta[i])),mae:mean(abs),peak:Math.max(...abs)};
    }
    result['pin'+suffix+' / soft'+suffix]=changes;
  }
  return result;
}
async function collect(root,archive) {
  const dest=archive?__dirname:root;
  const audit=json(join(dest,'audit.json')),r=json(join(dest,'readings.json'));
  const detail=join(root,'section');
  const data={tip:audit.sites.tip,mask:json(join(detail,'mask.json')),frames:{},plates:{}};
  checks(data.mask,audit.sites);
  for(const tag of seeded) {
    const stem='night-'+tag,path=join(root,'frames',stem);
    const files=r.frames[stem].files;
    for(const ext of ['-Star.exr','.png']) assert.equal(digest(path+ext),files[stem+ext]);
    const img=await pixels(path+'.png');
    const g=gate(box);
    data.frames[tag]={receipt:r.frames[stem].receipt,scale:1,
      star:grid(light(path+'-Star.exr',box).at,1),print:grid(p=>crop(img,g(p)),1)};
  }
  for(const k of windows) {
    const path=join(detail,k),info=json(path+'.json');
    assert.equal(info.tag,k);
    assert.equal(info.mask,digest(join(detail,'mask.json')));
    assert.equal(info.probe,digest(join(__dirname,'section.py')));
    assert.deepEqual(info.worker,audit.worker);
    assert.equal(info.audit,r.audit);
    assert.deepEqual(info.clip,clip);
    assert.deepEqual(info.size,[84,84]);
    assert.deepEqual(info.fullSize,[4096,2304]);
    assert.equal(info.mood,'night');
    assert.equal(info.model,r.moods.night.receipt);
    assert.equal(info.seed,1827);
    assert.equal(info.modifiedFaces,r.faces);
    for(const key of Object.keys(r.held)) assert.deepEqual(info[key],r.held[key]);
    assert.deepEqual(info.natural,r.moods.night.key);
    assert.deepEqual(info.lights,r.moods.night.lights);
    assert.deepEqual(info.output,audit.energy[k].total);
    assert.deepEqual(info.treatment,audit.settings[k]);
    for(const [file,h] of Object.entries(info.files)) assert.equal(digest(join(detail,file)),h);
    const groups=info.lightgroups.map(g=>light(path+'-'+g+'.exr',clip));
    const combined=light(path+'.exr',clip),star=groups[info.lightgroups.indexOf('Star')];
    let worst=0;
    for(let c=0;c<3;c++) for(let i=0;i<84*84;i++) {
      const v=combined.planes[c][i],sum=groups.reduce((s,f)=>s+f.planes[c][i],0);
      worst=Math.max(worst,Math.abs(v-sum)/Math.max(1,Math.abs(v)));
    }
    assert(worst<.00001);
    const img=await pixels(path+'.png'),g=gate(clip);
    assert.equal(img.length,84*84*3);
    const name=k+'-4x',file='plates/'+name+'.webp';
    data.frames[name]={scale:4,receipt:digest(path+'.json'),device:info.device,model:info.model,
      samples:info.samples,seed:info.seed,probe:info.probe,files:info.files,scaledResidual:worst,
      star:grid(star.at,4),print:grid(p=>crop(img,g(p)),4)};
    if(archive) {
      await sharp(img,{raw:{width:84,height:84,channels:3}}).webp({lossless:true}).toFile(join(dest,file));
      data.plates[file]=digest(join(dest,file));
    }
  }
  data.results=summarise(data);
  fs.writeFileSync(join(dest,'section.json'),JSON.stringify(data)+'\n');
  console.log('Checked 21 × 21 pixels in four native and two 4× centre windows.');
}
async function verify(r,a) {
  const data=json(join(__dirname,'section.json'));
  checks(data.mask,a.sites);
  assert.deepEqual(data.tip,a.sites.tip);
  for(const key of [...seeded,'pin-4x','soft-4x']) {
    const f=data.frames[key],fine=key.endsWith('-4x');
    const file='plates/'+(fine?key:'night-'+key)+'.webp';
    const img=await pixels(join(__dirname,file));
    const addr=gate(fine?clip:box);
    assert.equal(f.scale,fine?4:1);
    assert.deepEqual(grid(p=>crop(img,addr(p)),f.scale),f.print);
    if(fine) {
      assert.equal(digest(join(__dirname,file)),data.plates[file]);
      assert.equal(img.length,84*84*3);
      assert.equal(f.model,r.moods.night.receipt);
      assert.equal(f.probe,digest(join(__dirname,'section.py')));
      assert.equal(f.seed,1827);
      assert.equal(f.samples,r.held.samples);
      assert(f.scaledResidual<.00001);
      assert.deepEqual(f.device,r.held.device);
    } else {
      const frame=r.frames['night-'+key];
      assert.equal(f.receipt,frame.receipt);
      assert.equal(f.star[offset([229,186])],frame.raw.spot.cells[4]);
      for(let x=219;x<240;x++)
        assert.equal(f.star[offset([x,186])],frame.raw.throughTip[x-185]);
    }
  }
  assert.deepEqual(summarise(data),data.results);
}
module.exports={verify};
if(require.main===module) {
  const args=process.argv.slice(2).filter(t=>t!=='--archive');
  collect(resolve(args[0]||'D:/Constellate-render-cache/TideGate/signal/lantern-9'),
          process.argv.includes('--archive')).catch(e=>{console.error(e);process.exitCode=1;});
}
