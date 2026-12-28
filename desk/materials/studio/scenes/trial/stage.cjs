'use strict';
// A packed staging file decouples this whole day from other object studies in
// progress. A new stage is explicit. Never switch model versions mid-sequence.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const M=require('../model.js');
const root=path.resolve(__dirname,'../..');
const cache=process.env.STAR_GLASS_CACHE?path.resolve(process.env.STAR_GLASS_CACHE):path.join(root,'.work/star-glass');
const base=path.join(cache,'prints');
const read=f=>fs.readFileSync(f);
const hash=b=>createHash('sha256').update(b).digest('hex');
const digest=o=>hash(JSON.stringify(o));
const pathFor=label=>{
  assert(typeof label==='string'&&/^[a-z][a-z0-9-]{0,40}$/.test(label)&&
    !/^(?:con|prn|aux|nul|com[0-9]|lpt[0-9])$/i.test(label),'Use a short study name');
  return path.join(base,label);
};
const json=p=>JSON.parse(read(p));
const write=(p,x)=>fs.writeFileSync(p,JSON.stringify(x,null,2)+'\n');
const names=['atelier','stage','almanac','binary','nook','lens','pigment','air'];
const studyFiles=()=>Object.fromEntries(names.map(name=>{
  const f=name+'.py';
  return [f,hash(read(path.join(__dirname,f)).toString('utf8').replace(/\r\n/g,'\n'))];
}));
function inputs(){
  const edition=require('../edition/runner.cjs');
  const material=edition.planFor(M.create(),{only:['reading-lamp','atlas']}).sources;
  // Inspection-only crop scripts can be edited while a colleague composes
  // a room. They are never imported by the two builders.
  for(const entry of Object.values(material.revisions)){
    delete entry.files['proof.py'];
    entry.sha256=digest(entry.files);
  }
  return {material,study:studyFiles()};
}
function worker(dir,jobs,moduleName='scenes.trial.atelier'){
  assert(['scenes.trial.atelier','scenes.chamber.render'].includes(moduleName));
  assert(Array.isArray(jobs)&&jobs.length);
  const env={...process.env,PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',PYTHONHASHSEED:'0',
    PYTHONPATH:[root,path.join(root,'.work/blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    TEMP:dir,TMP:dir,BLENDER_USER_RESOURCES:path.join(dir,'user')};
  const python=env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const start=Date.now();
  const frames=jobs.filter(j=>!j.freeze);
  let flags=['-u','-B'];
  if(frames.length&&moduleName==='scenes.trial.atelier'){
    const cycles=require('../../composer/cycles.cjs');
    assert(frames.every(j=>j.backend===frames[0].backend));
    cycles.environment(env,frames[0].backend);
    flags=cycles.launch;
  }
  const r=spawnSync(python,[...flags,'-m',moduleName],{
    env,cwd:root,input:JSON.stringify(jobs),windowsHide:true,encoding:'utf8',maxBuffer:12*1024*1024
  });
  const duration=(Date.now()-start)/1000;
  console.log('Blender',jobs.length,'job(s) in',duration,'s');
  if(r.error)throw r.error;
  const lines=r.stdout.split(/\r?\n/).filter(x=>x.startsWith('ATELIER '));
  if(r.status!==0||lines.length!==jobs.length){
    const messages=r.stdout.split(/\r?\n/).filter(x=>!x.startsWith('ATELIER '));
    throw Error('Blender exit '+r.status+'. '+messages.join('\n').slice(-940)+r.stderr.slice(-1570));
  }
  const results=lines.map(line=>JSON.parse(line.slice(8)));
  if(frames.length){
    const events=r.stdout.split(/\r?\n/).filter(s=>s.startsWith('CYCLES_DEVICE '));
    assert.equal(events.length,frames.length,'Every frame must confirm its backend');
    const cycles=require('../../composer/cycles.cjs');
    events.forEach((s,i)=>assert.equal(cycles.recorded(s,frames[i].backend).device,
      results[jobs.indexOf(frames[i])].device,'Adapter changed during exposure'));
  }
  return results;
}
// Read the two builders once. Imports nested inside either builder (including
// the engraved plates) must see the same revision, even on a long build.
function snapshot(dir,sources){
  const tree=fs.mkdtempSync(path.join(dir,'subjects-'));
  const checkout=path.resolve(root,'../../..');
  const bytes=new Map();
  function take(src,expected){
    assert(/^[a-zA-Z0-9._/-]+$/.test(src)&&!src.split('/').includes('..')&&!path.isAbsolute(src));
    const input=path.resolve(checkout,src);
    const target=path.resolve(tree,src);
    const b=read(input);
    if(expected){
      const normalized=/\.(py|cjs|js|json)$/.test(src)?b.toString('utf8').replace(/\r\n/g,'\n'):b;
      assert.equal(hash(normalized),expected,'Changed before capture: '+src);
    }
    fs.mkdirSync(path.dirname(target),{recursive:true});
    fs.writeFileSync(target,b,{flag:'wx'});
    bytes.set(target,hash(b));
  }
  for(const key of Object.keys(sources.material.revisions)){
    assert(['star-glass','reading-lamp','atlas'].includes(key));
    const prefix='desk/materials/studio/scenes/studies/'+key.replaceAll('-','_')+'/';
    for(const [name,sha] of Object.entries(sources.material.revisions[key].files))take(prefix+name,sha);
  }
  take('assets/games/wow/fonts/Cinzel.ttf',sources.material.cinzel);
  take('assets/games/wow/fonts/OFL-Cinzel.txt');
  const verify=()=>{
    for(const [file,sha] of bytes)assert.equal(hash(read(file)),sha,'Changed local study input');
    const list=fs.readdirSync(tree,{recursive:true,withFileTypes:true}).filter(x=>!x.isDirectory());
    assert.equal(list.length,bytes.size,'Unexpected local study input');
    assert(list.every(x=>x.isFile()&&bytes.has(path.resolve(x.parentPath,x.name))));
  };
  verify();
  return {subjects:path.resolve(tree,'desk/materials/studio/scenes/studies'),verify};
}
function freeze(label){
  const dir=pathFor(label);
  fs.mkdirSync(dir,{recursive:true});
  const stage=path.join(dir,'Room.blend'),file=path.join(dir,'Room.json');
  assert(!fs.existsSync(file),'This stage already exists. Reuse it or pick another name.');
  const sources=inputs(),key=digest(sources);
  const copy=snapshot(dir,sources);
  assert.equal(digest(inputs()),key,'Sources changed before the snapshot. Repeat the freeze.');
  const job={stage,inputs:key,width:1664,samples:28,freeze:true,subjects:copy.subjects};
  const [report]=worker(dir,[job]);
  copy.verify();
  const after=inputs();
  // Only the two subjects came from a snapshot. All shared room code still
  // has to match after staging, as do the common materials and source maps.
  after.material.revisions=sources.material.revisions;
  after.material.cinzel=sources.material.cinzel;
  assert.equal(digest(after),key,'Shared sources changed during staging. Repeat the freeze.');
  const record={version:'nocturne.room-stage@1',scene:M.room.id,inputs:key,sources,
    stageSHA256:hash(read(stage)),...report};
  write(file,record);
  console.log('Fixed model',report.fixed.pieces,report.fixed.vertices,report.fixed.geometrySHA256,
    'with',report.packed.length,'packed maps. File size',fs.statSync(stage).size);
}
function get(label){
  const dir=pathFor(label),stage=path.join(dir,'Room.blend'),record=json(path.join(dir,'Room.json'));
  assert.equal(record.scene,M.room.id);
  assert.equal(record.version,'nocturne.room-stage@1');
  assert.equal(digest(record.sources),record.inputs);
  assert.equal(hash(read(stage)),record.stageSHA256,'Stage changed');
  // The packed objects stay available when their standalone studies advance.
  // Freeze records all eight Python hashes. Room.blend already contains the
  // geometry from almanac, binary, nook and lens. Reuse checks the other four
  // staging and lighting files along with the common room fingerprint.
  const now=studyFiles();
  assert.equal(require('./render.cjs').fingerprint(),record.sources.material.original,'Common room sources changed');
  for(const name of ['atelier.py','pigment.py','air.py','stage.py'])
    assert.equal(now[name],record.sources.study[name],'Lighting or staging source changed. Freeze a new study.');
  return {dir,stage,record};
}
module.exports={get,freeze,worker,pathFor,base,hash,digest,json,write,root,inputs,snapshot};
if(require.main===module){
  const [, ,cmd,label]=process.argv;
  if(cmd==='freeze')freeze(label);
  else if(cmd==='inspect')console.log(get(label).record.fixed);
  else throw Error('Choose freeze NAME or inspect NAME');
}
