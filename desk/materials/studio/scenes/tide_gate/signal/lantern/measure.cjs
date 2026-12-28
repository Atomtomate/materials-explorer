'use strict';
// node scenes/tide_gate/signal/lantern/measure.cjs [lantern] [edge] [joint] [--archive]
const fs=require('node:fs');
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const {read}=require('../../../trial/surfaces.cjs');
const {json,digest,sharp}=require('../globe/frames.cjs');
const {pixels}=require('../edge/measure.cjs');
const {R47,R23,box,marks,avg,gate,decode,scope,raw,printStats,pair,change,printChange}=require('./meters.cjs');
const lock=require('../edge/lock.json');
const model10='5d230d2f887d5b975f3335bb27d7a1cc608ca91b1607c392d1f0ba090f54af56';

function light(file,clip) {
  const [x0,y0,x1,y1]=clip;
  const image=read(file,x1-x0,y1-y0);
  const planes=['R','G','B'].map(c=>image['Linear.'+c]);
  for(const a of planes) assert(a.every(Number.isFinite));
  const addr=gate(clip);
  const at=p=>{
    const i=addr(p);
    return planes.map(a=>a[i]);
  };
  return {planes,at};
}

function originals(root) {
  const refs={};
  for(const [rev,direct] of [['model-9',lock.night],['model-10',model10]]) {
    const folder=join(root,rev);
    const file=join(folder,'night.json'),r=json(file);
    assert.equal(digest(file),direct);
    for(const [name,sha] of Object.entries(r.source))
      assert.equal(digest(join(folder,'code','scenes','tide_gate',name)),sha);
    assert.deepEqual(r.size,[1024,576]);
    assert.equal(r.seed,1827);
    assert.equal(r.fit.signal,'kite');
    const data=refs[rev]={receipt:direct,files:{},samples:r.samples,seed:r.seed,device:r.device,
        sourceCount:Object.keys(r.source).length,fit:r.fit,fittings:r.fittings,craft:r.craft};
    for(const k of ['Star','Pilot']) {
      const file='night-'+k+'.exr',path=join(folder,file);
      assert.equal(digest(path),r.files[file]);
      data.files[file]=r.files[file];
      data[k]=scope(k==='Star'?R47:R23,light(path,[0,0,1024,576]).at);
    }
  }
  return refs;
}

function readAll(folder,tag,r,ids,grid) {
  for(const [name,sha] of Object.entries(r.files)) assert.equal(digest(join(folder,name)),sha);
  const groups={},zero=[],layers={};
  for(const name of ['Combined',...r.lightgroups]) {
    const file=join(folder,tag+(name==='Combined'?'':'-'+name)+'.exr');
    const data=layers[name]=light(file,r.clip);
    const dark=data.planes.every(a=>a.every(x=>x===0));
    if(dark) zero.push(name);
    if(r.mood==='day'&&name!=='Combined'&&name!=='Natural') assert(dark);
    if(name==='Star') assert.equal(!dark,r.lights.Star);
    groups[name]=Object.fromEntries(Object.entries(ids).map(([k,points])=>[k,avg(points.map(data.at))]));
  }
  let maxResidual=0,scaledResidual=0;
  for(let c=0;c<3;c++) {
    const combined=layers.Combined.planes[c];
    const sources=r.lightgroups.map(g=>layers[g].planes[c]);
    for(let i=0;i<combined.length;i++) {
      const v=combined[i],e=Math.abs(v-sources.reduce((s,a)=>s+a[i],0));
      maxResidual=Math.max(maxResidual,e);
      scaledResidual=Math.max(scaledResidual,e/Math.max(1,Math.abs(v)));
    }
  }
  assert(scaledResidual<1e-5,'light group mismatch '+scaledResidual);
  const blue=(k,points)=>points.map(p=>layers[k].at(p)[2]);
  const samples={};
  for(const [k,q] of Object.entries(ids))
    samples[k]={star:blue('Star',q),combined:blue('Combined',q)};
  const result={groups,zero,maxResidual,scaledResidual,samples};
  if(grid) result.raw=raw(grid,layers.Star.at,layers.Combined.at);
  return result;
}

function assess(d) {
  const pairs={};
  for(const [name,rows] of Object.entries({native:d.frames,twice:d.marks})) {
    const series=pairs[name]={};
    for(const [tag,f] of Object.entries(rows)) {
      if(!f.lights.Star||f.mood!=='night') continue;
      const repeat=f.seed===7643?'2':'';
      const other='night-off-pin'+repeat;
      if(rows[other]) series[tag]=pair(f,rows[other]);
    }
  }
  return pairs;
}

async function test(folder,tag,grid,study,original,archive,type,alias) {
  const path=join(folder,tag+'.json'),r=json(path);
  const named=alias||tag;
  const twice=type==='marks';
  assert.equal(tag,r.tag);
  assert.equal(r.model,lock[r.mood]);
  assert.deepEqual(r.clip,twice?marks:box);
  assert.deepEqual(r.size,twice?[108,72]:[192,162]);
  assert.deepEqual(r.fullSize,twice?[2048,1152]:[1024,576]);
  assert.equal(r.seed,tag.endsWith('2')?7643:1827);
  for(const k of ['device','version','exposure','volumeBounces','clampIndirect','camera','samples',
                    'mood','natural','lightgroups','objects','faces']) assert.deepEqual(r[k],original[k]);
  const expected={...original.lights};
  if(tag.includes('-off-')) expected.Star=false;
  assert.deepEqual(r.lights,expected);
  if(!alias) {
    assert.equal(r.audit,study.audit);
    assert.equal(r.modifiedFaces,study.faces);
    assert.equal(r.bevel,study.bevel);
    assert.deepEqual(r.worker,study.worker);
    assert.equal(r.active,r.lights.Star);
  }
  const item=study[type][named]={tag,seed:r.seed,lights:r.lights,mood:r.mood,receipt:digest(path),
      model:r.model,files:r.files,treatment:r.treatment,output:r.outwardRGB,
      ...readAll(folder,tag,r,twice?grid.twice:grid.native,twice?null:grid)};
  if(tag.includes('-facets')) {
    assert.equal(r.direct,digest(join(folder,'..','direct.json')));
    assert.equal(r.trial,digest(join(__dirname,'trial.py')));
    item.trial=r.trial;
  }
  if(twice) {
    console.log('2x',tag,'Star B',...['near','far'].map(k=>item.groups.Star[k][2].toFixed(5)));
    return;
  }
  const img=await pixels(join(folder,tag+'.png'));
  assert.equal(img.length,192*162*3);
  item.print=printStats(grid,img);
  if(archive) {
    const name='plates/'+named+'.webp',out=join(__dirname,name);
    fs.mkdirSync(join(__dirname,'plates'),{recursive:true});
    await sharp(img,{raw:{width:192,height:162,channels:3}}).webp({lossless:true}).toFile(out);
    study.plates[name]=digest(out);
  }
  const p=item.print,q=item.raw;
  console.log(named,'peak',q.scope.peak.toFixed(2),'3x3',q.spot.heart.toFixed(2),'print',
              p.spot.heart.toFixed(1),p.sizes[512].centre,'white',p.sizes[1024].white,
              'B',...['near','far'].map(k=>item.groups.Star[k][2].toFixed(5)));
}

async function run() {
  const args=process.argv.slice(2).filter(t=>t!=='--archive');
  const archive=process.argv.includes('--archive');
  const base='D:/Constellate-render-cache/TideGate/';
  const root=resolve(args[0]||base+'signal/lantern-9');
  const edge=resolve(args[1]||base+'signal/globe-9');
  const joint=resolve(args[2]||base+'joint');
  const dest=archive?__dirname:root;
  const path=join(root,'audit.json');
  const audit=json(path);
  const study={audit:digest(path),worker:audit.worker,faces:audit.faces,bevel:audit.bevel,
      ideal:require('./cone.cjs').study(),
      originals:originals(joint),held:{},moods:{},frames:{},marks:{},plates:{}};
  if(fs.existsSync(join(root,'direct.json'))) {
    study.direct=json(join(root,'direct.json'));
    assert.equal(study.direct.audit,study.audit);
  } else if(archive) throw Error('Run the direct-path check first');
  const grid=decode(audit.sites);
  const original={};
  for(const mood of ['day','dawn','night']) {
    const file=join(joint,'model-9',mood+'.json'),r=original[mood]=json(file);
    assert.equal(digest(file),lock[mood]);
    const held=Object.fromEntries(['samples','objects','faces','lightgroups','device','version',
                     'camera','exposure','volumeBounces','clampIndirect'].map(k=>[k,r[k]]));
    if(mood==='day') study.held=held;
    assert.deepEqual(study.held,held);
    study.moods[mood]={key:r.natural,lights:r.lights,receipt:lock[mood]};
    const tag=mood+'-'+audit.bevel;
    if(archive) assert(fs.existsSync(join(edge,tag+'.json')),tag+' edge window missing');
    if(fs.existsSync(join(edge,tag+'.json')))
      await test(edge,tag,grid,study,r,archive,'frames',mood+'-kite');
  }
  for(const type of ['frames','marks']) {
    const folder=join(root,type);
    if(!fs.existsSync(folder)) continue;
    const files=fs.readdirSync(folder).filter(n=>/^(day|night|dawn)-.*\.json$/.test(n)).sort();
    for(const file of files) {
      const tag=file.slice(0,-5);
      await test(folder,tag,grid,study,original[tag.split('-')[0]],archive,type);
    }
  }
  study.pairs=assess(study);
  study.changes={};
  for(const [a,b] of [['night-pin','night-plain'],['night-pin2','night-plain2'],
                     ['night-pin','night-soft'],['night-plain2','night-plain'],
                     ['night-pin2','night-soft2'],['night-soft2','night-soft'],
                     ['night-soft','night-plain'],['night-soft2','night-plain2'],
                     ['dawn-pin','dawn-soft'],['dawn-soft','dawn-kite'],
                     ['night-pin2','night-pin'],['dawn-pin','dawn-kite'],['day-pin','day-kite'],
                     ['night-facets','night-pin'],['night-facets2','night-pin2'],['dawn-facets','dawn-pin']]) {
    if(!study.frames[a]||!study.frames[b]) continue;
    const paths=[a,b].map(k=>join(k.endsWith('-kite')?edge:join(root,'frames'),study.frames[k].tag));
    const result=study.changes[a+' / '+b]={a,b};
    for(const key of ['Star','Combined']) {
      const maps=paths.map(t=>light(t+(key==='Star'?'-Star':'')+'.exr',box).at);
      result[key]=change(grid,...maps);
    }
    result.print=printChange(grid,...await Promise.all(paths.map(t=>pixels(t+'.png'))));
  }
  if(archive) fs.copyFileSync(path,join(dest,'audit.json'));
  fs.writeFileSync(join(dest,'readings.json'),JSON.stringify(study,null,2)+'\n');
}
module.exports={originals,assess,light};
if(require.main===module) run().catch(e=>{console.error(e);process.exitCode=1;});
