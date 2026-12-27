'use strict';
// A packed model is the authority for geometry. The installed prints, if
// requested, must belong to that model and match the actual webp files.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const S=require('../../trial/stage.cjs');
const M=require('../../model.js');
const tables=require('./table.cjs');
const surface=require('./surface.cjs');
const frames=path.resolve(__dirname,'../../atelier');
const scratch=path.join(S.root,'.work/observatory-supervision/atelier-audit');
const inputs=['capture.py','rays.py','surface.cjs','../picking.py','table.cjs','catalog.cjs','build.cjs','../assignments.json',
  '../register.js','../objects.json','../map.js'];
const read=f=>fs.readFileSync(f,'utf8').replace(/\r\n/g,'\n');
const generator=()=>S.digest(inputs.map(name=>S.hash(read(path.join(__dirname,name)))));
const version='nocturne.atelier-inventory@1';
// The print schedule uses Auto at the authored state and an explicit
// override for the opposite state. The rig records which one supplied it.
function printAt(time,state){
  const normal=M.resolve(M.create(time));
  return normal.rig.reading.on===(state==='on')?normal:M.resolve(M.create(time,state));
}
const reference=printAt('06:15','off');

function identity(r){
  return {scene:r.scene,inputs:r.inputs,stageSHA256:r.stageSHA256,
    geometrySHA256:r.fixed.geometrySHA256,pieces:r.fixed.pieces};
}
function lightTypes(rig){
  const lights={...rig.ambientLights,...rig.reading.lights};
  return Object.fromEntries(Object.entries(lights).map(([name,value])=>[name,value.kind]));
}
function installed(id,dir=frames){
  const index=S.json(path.join(dir,'index.json'));
  assert.equal(index.scene,M.room.id);
  assert.equal(index.version,'nocturne.room-print@1');
  assert.equal(index.inputs,S.digest(index.sources),'Invalid Atelier source digest');
  assert.deepEqual(identity(index),id,'Different Atelier stage');
  const hashes=new Set();
  const lights=lightTypes(index.frames[reference.frame].light);
  for(const {time} of M.entries)for(const state of ['off','on']){
    const {spec,frame,rig}=printAt(time,state);
    const rec=index.frames[frame];
    assert(rec,'Missing '+frame);
    assert.deepEqual(rec.document,spec);
    assert.equal(rec.light.reading.on,state==='on');
    assert.equal(rec.light.reading.source,rig.reading.source);
    assert.deepEqual(lightTypes(rec.light),lights,'Different light objects in '+frame);
    const hash=S.hash(fs.readFileSync(path.join(dir,frame+'.webp')));
    assert.equal(hash,rec.webpSHA256,'Different Atelier frame '+frame);
    hashes.add(hash);
  }
  assert.equal(hashes.size,36);
  assert.equal(Object.keys(index.frames).length,36);
  return index;
}
function capture(ref,out){
  const {record,stage}=ref,{renderer,buildHash,studyDefaults,fixed,inputs}=record;
  const job={stage,inputs,renderer,buildHash,studyDefaults,fixed,frame:reference.frame,
    rig:reference.rig,width:1664,samples:28};
  const env={...process.env,PYTHONDONTWRITEBYTECODE:'1',PYTHONHASHSEED:'0',PYTHONIOENCODING:'utf-8',
    PYTHONPATH:[S.root,path.join(S.root,'.work/blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    TEMP:out,TMP:out,TMPDIR:out,BLENDER_USER_RESOURCES:path.join(out,'user'),
    OPENBLAS_NUM_THREADS:'1',OMP_NUM_THREADS:'1',MKL_NUM_THREADS:'1'};
  const python=env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const r=spawnSync(python,['-u','-B',path.join(__dirname,'capture.py')],{
    env,cwd:S.root,input:JSON.stringify(job),encoding:'utf8',windowsHide:true,maxBuffer:16*1024*1024
  });
  if(r.error)throw r.error;
  const marker='ATELIER_BOM ';
  const line=r.stdout.split(/\r?\n/).find(s=>s.startsWith(marker));
  if(r.status!==0||!line)throw Error('Atelier inventory failed. '+r.stderr.slice(-1700));
  return JSON.parse(line.slice(marker.length));
}

function csv(rows){
  const columns=Object.keys(rows[0]);
  const quote=s=>'"'+String(s).replaceAll('"','""')+'"';
  return [columns,...rows.map(o=>columns.map(k=>o[k]))].map(row=>row.map(quote).join(',')).join('\n')+'\n';
}
function markdown(rows,meta){
  const lines=['# Atelier object inventory','',
    'This stage has **'+meta.packed+' packed objects** and **'+meta.rig+' objects added by the lighting pass**. '+
    'The latter include the sky plane. Counts include hidden parts, assembly controls and the camera. '+
    'The table lists each family once, including effects and original items absent from this stage.','',
    'The same stage supplies the rendered views and the finished Atelier prints. '+
    'The brush pass uses depth and surface normals from the render. Its marks have no separate object IDs.','',
    'Importance runs from 1 for background detail to 5 for a focal subject. '+
    'Detail and target run from 1 for a silhouette to 5 for a verified reusable study. '+
    'These are provisional ratings for this composition. Shared features use another object’s surface.','',
    '[Item data](objects.csv) · [Every named object](parts.csv) · [Stage identity](manifest.json)','',
    'Geometry SHA-256 \u0060'+meta.identity.geometrySHA256+'\u0060',''];
  const groups=new Map();
  for(const row of rows){
    if(!groups.has(row.group))groups.set(row.group,[]);
    groups.get(row.group).push(row);
  }
  for(const [group,list] of groups){
    lines.push('## '+group,'','| Item | Status | Objects | Importance | Detail | Target | Role |',
      '|---|---|---:|---:|---:|---:|---|');
    for(const r of list){
      const cells=[r.name,r.status,r.objects,r.importance,r.detail,r.target,r.role];
      lines.push('| '+cells.map(v=>String(v===''?'—':v).replaceAll('|','\\|')).join(' | ')+' |');
    }
    lines.push('');
  }
  return lines.join('\n');
}
const outputs=['objects.csv','parts.csv','TABLE.md','room.js'];
function generate(id,raw,index){
  const packed=raw.items.filter(n=>!n.afterStage);
  const rig=raw.items.filter(n=>n.afterStage);
  assert.equal(packed.filter(n=>n.type==='MESH'||n.type==='CURVE').length,id.pieces);
  assert.equal(packed.filter(n=>n.type==='CAMERA').length,1);
  assert(rig.every(n=>(n.type==='LIGHT'&&n.light&&n.lightData)||n.name==='Outer sky'));
  // Atelier indexes the light data. Blender gives the object its own name
  // when a mesh already occupies it, as with the Niche display and its lamp.
  const lamps=rig.filter(n=>n.type==='LIGHT');
  const lights=Object.fromEntries(lamps.map(n=>[n.lightData,n.light]));
  assert.equal(Object.keys(lights).length,lamps.length,'Duplicate light data name');
  assert.deepEqual(lightTypes(raw.rig),lights,'Missing or renamed lights in the realized rig');
  if(index){
    assert.deepEqual(identity(index),id);
    assert.deepEqual(raw.rig,index.frames[reference.frame].light,'Different installed light rig');
  }
  const {families,parts}=tables(raw.items);
  const meta={version,identity:id,generatorSHA256:generator(),reference:reference.frame,
    ...(index?{indexSHA256:S.digest(index)}:{}),packed:packed.length,rig:rig.length,
    objects:parts.length,families:families.length};
  const code=surface.script(meta,families,parts,raw);
  meta.picker=surface.verify(code,meta,raw);
  const files={'objects.csv':csv(families),'parts.csv':csv(parts),'TABLE.md':markdown(families,meta),'room.js':code};
  meta.files=Object.fromEntries(outputs.map(f=>[f,S.hash(files[f])]));
  return {...files,'manifest.json':JSON.stringify(meta,null,2)+'\n'};
}
function verify(out,record){
  const meta=S.json(path.join(out,'manifest.json'));
  assert.equal(meta.version,version);
  assert.equal(meta.generatorSHA256,generator(),'Inventory sources changed');
  if(record)assert.deepEqual(meta.identity,identity(record),'Different packed room');
  else assert.equal(meta.indexSHA256,S.digest(installed(meta.identity)),'Atelier index changed');
  for(const name of outputs)
    assert.equal(S.hash(read(path.join(out,name))),meta.files[name],'Different '+name);
  const evidence=record?S.json(path.join(out,'capture.json')):null;
  if(evidence)assert.deepEqual(evidence.identity,meta.identity,'Different native map capture');
  const {surfaces,cells,compared}=surface.verify(read(path.join(out,'room.js')),meta,evidence);
  console.log(meta.families,'families ·',meta.objects,'objects ·',surfaces,'surfaces ·',cells,'hits ·',
    compared,'native checks · geometry',meta.identity.geometrySHA256);
}
function run(action,label){
  assert(['preview','publish','check'].includes(action),'Choose preview NAME, publish NAME or check [NAME]');
  const publish=action==='publish';
  if(action==='check'&&!label)return verify(__dirname);
  assert(label,'Give the packed stage name');
  const ref=S.get(label),id=identity(ref.record);
  const dir=path.join(scratch,label);
  if(action==='check')return verify(dir,ref.record);
  const before=generator();
  const index=publish?installed(id):null;
  fs.mkdirSync(dir,{recursive:true});
  const raw=capture(ref,dir);
  assert.deepEqual(id,identity(S.get(label).record),'Packed room changed during inspection');
  assert.equal(before,generator(),'Inventory sources changed during inspection');
  // Keep the native evidence local so a new family can be inspected even
  // when its lack of an owner correctly stops table generation.
  if(!publish)S.write(path.join(dir,'capture.json'),{identity:id,...raw});
  const files=generate(id,raw,index);
  const out=publish?__dirname:dir;
  for(const [name,text] of Object.entries(files)){
    const file=path.join(out,name);
    if(!fs.existsSync(file)||read(file)!==text)fs.writeFileSync(file,text);
  }
  verify(out,publish?null:ref.record);
}
module.exports={generate,identity,installed,verify};
if(require.main===module)run(...process.argv.slice(2));
