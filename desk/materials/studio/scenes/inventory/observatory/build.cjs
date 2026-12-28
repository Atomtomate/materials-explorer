'use strict';
// Verify the installed prints separately from the native, read-only capture.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const S=require('../../chamber/stage.cjs');
const day=require('../../chamber/day.cjs');
const M=require('../../model.js');
const surface=require('./surface.cjs');
const scratch=path.join(S.root,'.work/observatory-supervision/observatory-audit');
const captureFile=path.join(scratch,'capture.json');
const frames=path.resolve(__dirname,'../../observatory');
const version='nocturne.observatory-inventory@1';
const reference=M.resolve(M.create('06:15'));
const read=f=>fs.readFileSync(f,'utf8').replace(/\r\n/g,'\n');
const inputs=['build.cjs','capture.py','surface.cjs','table.cjs','catalog.cjs','../assignments.json',
  '../staged/rays.py','../staged/surface.cjs','../picking.py','../../trial/evidence.py',
  '../../../library/components/test_gauge.py','../../../library/components/host_qa.py'];
const generator=()=>S.digest(inputs.map(name=>[name,S.hash(read(path.join(__dirname,name)))]));
const outputs=['objects.csv','parts.csv','TABLE.md','room.js'];
const {countBy}=surface;

function identity(r){
  return {scene:r.scene,inputs:r.inputs,stageSHA256:r.stageSHA256,
    geometrySHA256:r.fixed.geometrySHA256,pieces:r.fixed.pieces};
}

function print(index){
  const {version,renderer,buildHash,backend,device,width,height,threads,samples,guideSHA256}=index;
  return {version,renderer,buildHash,backend,device,width,height,threads,samples,guideSHA256,
    frames:Object.keys(index.frames).length,vertices:index.fixed.vertices,
    fixedSHA256:S.digest(index.fixed),rigSHA256:S.digest(index.frames[reference.frame].light)};
}

function lightTypes(rig){
  return Object.fromEntries(Object.entries({...rig.ambientLights,...rig.reading.lights})
    .map(([name,value])=>[name,value.kind]));
}

async function installed(dir=frames){
  const index=S.json(path.join(dir,'index.json'));
  assert.equal(index.version,'nocturne.observatory@1');
  assert.equal(index.inputs,S.digest(index.sources),'Different Observatory sources');
  assert.equal(index.scene,M.room.id);
  assert.deepEqual([index.width,index.height,index.samples],[2304,1296,48]);
  const lights=lightTypes(index.frames[reference.frame].light);
  const files=new Map();
  for(const doc of require('../../trial/render.cjs').all()){
    const {frame,rig}=M.resolve(doc);
    const entry=index.frames[frame];
    assert(entry,'Missing Observatory frame '+frame);
    assert.equal(entry.light.reading.source,rig.reading.source,'Wrong lamp command at '+frame);
    assert.deepEqual(lightTypes(entry.light),lights,'Lighting object mismatch at '+frame);
    files.set(frame,fs.readFileSync(path.join(dir,frame+'.webp')));
  }
  // The print suite checks every document, encoded digest and image size,
  // paired rig, switch and sampled page response. No renderer is invoked.
  await day.check(index,files);
  return index;
}

async function nativeFrames(label,index){
  const dir=path.join(S.pathFor(label),'final');
  // collect only reads an existing batch. Check it is present before even
  // asking for its pinned adapter, so this path never probes a new device.
  assert(S.json(path.join(dir,'0615-off.json')).plan.backend===index.backend);
  const cached=await day.collect({label,profile:'final',threads:index.threads,backend:index.backend});
  assert.deepEqual(cached.index,index,'The native frame records disagree with the published prints');
}

function validate(raw,index){
  assert.deepEqual(raw.identity,identity(index),'Different Observatory room');
  assert.deepEqual(raw.rig,index.frames[reference.frame].light,'Different installed light rig');
  const packed=raw.items.filter(n=>!n.afterStage),rig=raw.items.filter(n=>n.afterStage);
  assert.equal(new Set(raw.items.map(o=>o.name)).size,raw.items.length);
  assert.equal(packed.filter(o=>o.type==='MESH'||o.type==='CURVE').length,index.fixed.pieces);
  assert.equal(packed.filter(o=>o.type==='CAMERA').length,1);
  assert.equal(rig.filter(o=>o.name==='Outer sky'&&o.type==='MESH').length,1);
  const lamps=rig.filter(o=>o.type==='LIGHT');
  assert.equal(lamps.length,rig.length-1);
  assert.equal(new Set(lamps.map(o=>o.lightData)).size,lamps.length);
  assert.deepEqual(Object.fromEntries(lamps.map(o=>[o.lightData,o.light])),lightTypes(raw.rig));
  assert.equal(Buffer.from(raw.picker.grid,'base64').length,index.width*index.height/2);
  assert(raw.picker.compared>0,'Missing independent Blender traversal');
  return {packed:packed.length,rig:rig.length,objects:raw.items.length,
    types:countBy(raw.items,'type'),lights:countBy(lamps,'light')};
}

function capture(label,index){
  const {record,stage}=S.get(label);
  for(const key of ['scene','inputs','stageSHA256','fixed','renderer','buildHash','studyDefaults','sources'])
    assert.deepEqual(record[key],index[key],'Different Observatory '+key);
  const {inputs,renderer,buildHash,studyDefaults,fixed,width,height,samples}=index;
  const job={stage,inputs,renderer,buildHash,studyDefaults,fixed,width,height,samples,
    frame:reference.frame,rig:reference.rig};
  fs.mkdirSync(scratch,{recursive:true});
  const env={...process.env,PYTHONDONTWRITEBYTECODE:'1',PYTHONHASHSEED:'0',PYTHONIOENCODING:'utf-8',
    PYTHONPATH:[S.root,path.join(S.root,'.work/blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    TEMP:scratch,TMP:scratch,TMPDIR:scratch,BLENDER_USER_RESOURCES:path.join(scratch,'user'),
    OPENBLAS_NUM_THREADS:'1',OMP_NUM_THREADS:'1',MKL_NUM_THREADS:'1'};
  const python=env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const result=spawnSync(python,['-u','-B',path.join(__dirname,'capture.py')],{
    env,cwd:S.root,input:JSON.stringify(job),encoding:'utf8',windowsHide:true,maxBuffer:24*1024*1024
  });
  if(result.error)throw result.error;
  const marker='OBSERVATORY_BOM ';
  const lines=result.stdout.split(/\r?\n/).filter(s=>s.startsWith(marker));
  if(result.status!==0||lines.length!==1)
    throw Error('Observatory inventory failed. '+result.stderr.slice(-2500)+' '+result.stdout.slice(-600));
  const raw={identity:identity(record),...JSON.parse(lines[0].slice(marker.length))};
  assert.deepEqual(S.get(label).record,record,'Packed room changed during inspection');
  validate(raw,index);
  if(!fs.existsSync(captureFile)||S.digest(S.json(captureFile))!==S.digest(raw))S.write(captureFile,raw);
  console.log(raw.items.length,'objects,',raw.picker.compared,'independent scene checks');
  return raw;
}

function csv(rows){
  const keys=Object.keys(rows[0]);
  const quote=s=>'"'+String(s).replaceAll('"','""')+'"';
  return [keys,...rows.map(row=>keys.map(k=>row[k]))].map(r=>r.map(quote).join(',')).join('\n')+'\n';
}

function markdown(rows,meta){
  const lines=['# Observatory object inventory','',
    '[Pick a part](../index.html#edition=observatory) · [Reading guide](README.md) · [Item data](objects.csv) · [Named objects](parts.csv) · [Verification](manifest.json)','',
    'The packed room contains '+meta.packed+' objects. Lighting adds '+(meta.rig-1)+' sources and the sky plane. '+
    'Each of the '+meta.objects+' names has one owner. Shared details and effects can refer to an existing surface without adding a part.','',
    'Importance runs from 1 for background detail to 5 for a focal subject. Detail and target run from 1 for a silhouette to 5 for a verified reusable study. '+
    'Ratings are provisional. Absent features have no scores.',''];
  for(const [group,list] of Object.entries(Object.groupBy(rows,r=>r.group))){
    lines.push('## '+group,'','| Item | Status | Objects | Importance | Detail | Target | Role |',
      '|---|---|---:|---:|---:|---:|---|');
    for(const row of list){
      const cells=[row.name,row.status,row.objects,row.importance,row.detail,row.target,row.role];
      lines.push('| '+cells.map(v=>String(v===''?'—':v).replaceAll('|','\\|')).join(' | ')+' |');
    }
    lines.push('');
  }
  return lines.join('\n');
}

function generate(raw,index){
  const counts=validate(raw,index);
  const {families,parts}=require('./table.cjs')(raw.items);
  const meta={version,identity:identity(index),reference:reference.frame,print:print(index),
    indexSHA256:S.digest(index),captureSHA256:S.digest(raw),generatorSHA256:generator(),
    ...counts,families:families.length,roles:countBy(families,'status')};
  const code=surface.script(meta,families,parts,raw);
  meta.picker=surface.verify(code,meta,raw);
  const files={'objects.csv':csv(families),'parts.csv':csv(parts),'TABLE.md':markdown(families,meta),'room.js':code};
  meta.files=Object.fromEntries(outputs.map(f=>[f,S.hash(files[f])]));
  return {...files,'manifest.json':JSON.stringify(meta,null,2)+'\n'};
}

function verify(out,index,raw){
  const meta=S.json(path.join(out,'manifest.json'));
  assert.equal(meta.version,version);
  assert.equal(meta.reference,reference.frame);
  assert.equal(meta.generatorSHA256,generator(),'Inventory sources changed');
  assert.equal(meta.indexSHA256,S.digest(index),'Observatory index changed');
  assert.deepEqual(meta.identity,identity(index));
  assert.deepEqual(meta.print,print(index));
  for(const file of outputs)assert.equal(S.hash(read(path.join(out,file))),meta.files[file],'Different '+file);
  if(raw){
    assert.equal(meta.captureSHA256,S.digest(raw),'Native capture changed');
    for(const [file,text] of Object.entries(generate(raw,index)))assert.equal(read(path.join(out,file)),text,file);
  }else surface.verify(read(path.join(out,'room.js')),meta);
  console.log(meta.families,'families ·',meta.objects,'objects ·',meta.picker.surfaces,'sampled surfaces ·',
    meta.picker.cells,'hits ·',meta.picker.compared,'native checks · geometry',meta.identity.geometrySHA256);
  return meta;
}

async function run(action,label,...extra){
  assert(!extra.length&&['capture','preview','publish','check'].includes(action),
    'Choose capture NAME, preview NAME, publish NAME or check [NAME]');
  const index=await installed();
  if(action==='check'&&!label)return verify(__dirname,index);
  assert(label,'Give the packed stage name');
  if(action==='capture')return capture(label,index);
  if(action==='check'){
    assert.deepEqual(identity(S.get(label).record),identity(index));
    return verify(scratch,index,S.json(captureFile));
  }
  const before=generator(),publish=action==='publish';
  if(publish)await nativeFrames(label,index);
  const raw=capture(label,index),files=generate(raw,index);
  assert.equal(before,generator(),'Inventory sources changed during inspection');
  assert.equal(S.digest(await installed()),S.digest(index),'Prints changed during inspection');
  const out=publish?__dirname:scratch;
  for(const [name,text] of Object.entries(files)){
    const dest=path.join(out,name);
    if(!fs.existsSync(dest)||read(dest)!==text)fs.writeFileSync(dest,text);
  }
  return verify(out,index,raw);
}
module.exports={generate,identity,installed,verify,validate,nativeFrames,capture};
if(require.main===module)run(...process.argv.slice(2)).catch(err=>{console.error(err.message);process.exitCode=1;});
