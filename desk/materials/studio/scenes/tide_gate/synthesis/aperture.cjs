'use strict';
// node aperture.cjs [path/to/joint/hatch-3] prints counts from a saved or raw survey.
// Add --extract with a cache directory for a fresh, compact JSON record on stdout.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./groups.cjs');

const names=['id','x','y','sun','samples','open','closed','repeat'];
function extract(dir) {
  const meter=path.join(dir,'measure.json'), csv=path.join(dir,'fibres.csv');
  const m=JSON.parse(fs.readFileSync(meter,'utf8'));
  const [header,...lines]=fs.readFileSync(csv,'utf8').trim().split(/\r?\n/);
  const fields=header.split(',');
  assert(names.every(k=>fields.includes(k)));
  const rows=lines.map(line=>{
    const tokens=line.split(',');
    assert.equal(tokens.length,fields.length);
    return names.map(k=>{
      const s=tokens[fields.indexOf(k)];
      if(k==='sun') {assert(['false','true'].includes(s)); return Number(s==='true');}
      assert(s && Number.isFinite(Number(s)));
      return Number(s);
    });
  });
  assert.equal(rows.length,m.disks.visible);
  assert.equal(Object.keys(m.frames).length,8);
  const seeds={};
  for(const [name,frame] of Object.entries(m.frames)) {
    const file='dawn-'+name+'.exr';
    assert.equal(digest(path.join(dir,file)),frame.files[file],file);
    assert.equal(frame.dust.layoutSeed,727);
    assert.equal(frame.dust.shutter,name.startsWith('closed')?'closed':'open');
    assert.equal(frame.dust.motes,['field','closed','repeat'].includes(name)?234:0);
    assert.equal(frame.dust.scatterPerMetre,['control','closed-clear'].includes(name)?0:.35);
    seeds[name]=frame.seed;
  }
  assert.equal(m.size[0],1440);
  assert.equal(m.sun.azimuth,22.5);
  return {measurement:digest(meter),csv:digest(csv),survey:digest(path.join(dir,'survey.json')),meter:m.meterSHA256,
    source:m.source['dust/module.py'],size:m.size,samples:m.samples,seeds,azimuth:m.sun.azimuth,
    strips:m.strips,threshold:m.disks.threshold,blankP99:m.disks.blankP99,
    blankTests:m.disks.blankTests,header:names,rows};
}

function analyze(d) {
  assert.deepEqual(d.header,names);
  assert.equal(new Set(d.rows.map(r=>r[0])).size,d.rows.length);
  assert(d.rows.every(r=>r.length===names.length && r.every(Number.isFinite)));
  assert(d.threshold>=d.blankP99);
  const all=d.rows.map(row=>Object.fromEntries(names.map((k,i)=>[k,row[i]])));
  // Intersection by site, not a difference of two marginal counts.
  const tally=(items,t)=>{
    const observed=items.filter(p=>Math.min(p.open,p.repeat)>t);
    return {n:items.length,repeatable:observed.length,closed:items.filter(p=>p.closed>t).length,
      fallsBelow:observed.filter(p=>p.closed<=t).length,
      excess:observed.filter(p=>Math.min(p.open,p.repeat)-p.closed>t).length};
  };
  const subset=sites=>{
    const result={};
    for (const [k,pick] of Object.entries({centre:p=>p.sun,edge:p=>!p.sun&&p.samples>0,
      shaded:p=>!p.sun&&!p.samples})) result[k]=tally(sites.filter(pick),d.threshold);
    return result;
  };
  const separate=all.filter(p=>all.every(q=>p===q||Math.hypot(p.x-q.x,p.y-q.y)>4.5));
  const centre=all.filter(p=>p.sun);
  return {all:subset(all),disjoint:subset(separate),
    sensitivity:[.025,.05,.1].map(t=>({t,...tally(centre,t)}))};
}
// At the mounted bearing, distinguish a new passing centre from one that survives denoising.
function fitted() {
  const meter=require('../dust/fit_open.json');
  assert.deepEqual(meter.seeds,[1827,948]);
  const file=path.resolve(__dirname,'../dust/fit_open.csv');
  const [header,...lines]=fs.readFileSync(file,'utf8').trim().split(/\r?\n/);
  assert.equal(header,'mode,gate,id,group,original1827,original948,graded1827,graded948,air1827,air948');
  const rows=lines.map(l=>{
    const [mode,w,j,group,...values]=l.split(',');
    const v=values.map(Number);
    assert(v.length===6 && v.every(Number.isFinite));
    return {mode,w:+w,id:+j,group,min:[0,2,4].map(k=>Math.min(v[k],v[k+1]))};
  });
  const result={};
  for(const mode of ['raw','clean']){
    result[mode]={};
    for(const w of [360,720,1440]){
      const group=meter[mode][w];
      const pool=rows.filter(v=>v.w===w&&v.mode===mode);
      const direct=pool.filter(v=>['partial','full'].includes(v.group));
      assert.equal(new Set(pool.map(r=>r.id)).size,pool.length);
      assert.equal(direct.length,group.direct.n);
      const pass=(k,t)=>direct.filter(v=>v.min[k]>t).map(v=>v.id);
      const counts=t=>[0,1,2].map(k=>pass(k,t).length);
      const t=meter.threshold;
      const base=pass(0,t),graded=pass(1,t);
      assert.deepEqual(counts(t),['original','graded','air'].map(k=>group.direct[k].both));
      const gain=graded.filter(i=>!base.includes(i)),lost=base.filter(i=>!graded.includes(i));
      assert.equal(gain.length,group.direct.gain);assert.equal(lost.length,group.direct.lost);
      result[mode][w]={gain,lost,counts:Object.fromEntries([.005,.01,.02,.04,.08,.16,.32].map(x=>[x,counts(x)]))};
      if(w===720)result[mode][w].sites=[5,131,135,140,203,216].map(id=>pool.find(v=>v.id===id));
    }
  }
  return result;
}
if(require.main===module && process.argv[2]==='--fitted')console.log(JSON.stringify(fitted(),null,2));
else if(require.main===module) {
  const [dir,mode]=process.argv.slice(2);
  assert(!mode||mode==='--extract');
  const d=dir?extract(dir):require('./aperture.json');
  if (mode==='--extract') {
    const {rows,...meta}=d;
    console.log(JSON.stringify(meta,null,2).slice(0,-2)+',\n  "rows": [\n    '+
      rows.map(row=>JSON.stringify(row)).join(',\n    ')+'\n  ]\n}');
  } else console.log(JSON.stringify(analyze(d),null,2));
}
module.exports={extract,analyze,fitted};
