#!/usr/bin/env node
'use strict';
// Run from desk/materials/studio. The default destination is the private work
// directory. --publish installs four control shots and two colour variants.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const sharp=require('sharp');
const P=require('../library/station/engine.js');
const {root,work,sha,write}=require('./store.cjs');

const out=path.resolve(root,'../../../output/nocturne');
const destination=path.join(out,'scene-trial');
const sandbox=path.join(work,'scene-trial');
const names=['window','platform'];
const stamp=(setting,light)=>'native-'+setting+(setting===light?'':'-'+light);
const json=data=>JSON.stringify(data,null,2)+'\n';
const read=file=>fs.readFileSync(file);
const nativeInput=path.join(root,'library/trial');
const usage=`node composer/scene-trial.cjs [window|platform] [--check | --draft] [--blend] [--cross]
node composer/scene-trial.cjs [window|platform] --design FILE.json [--check | --draft] [--blend]
node composer/scene-trial.cjs --publish

Use the two original examples or a full, front-facing Station JSON from the editor.
Omitting the setting builds both. --cross tries each original light in both settings.
--check tests geometry without rendering. --draft renders 1152 px at 12 samples.
--blend also saves an editable, packed file for the selected design in each setting.
All working files go to .work/scene-trial. Only --publish installs the six final
images, variant JSON, scenes and measurements under output/nocturne/scene-trial.`;

function design(bytes){
  const text=bytes.toString('utf8');
  const scene=P.resolve(P.parse(text));
  assert.deepEqual(P.fromHash(P.link(scene.spec).slice('index.html'.length)),scene.spec);
  const c=scene.camera;
  assert(c.view==='full' && c.yawDeg===0 && c.tiltDeg===0,
    'This study requires the full, front-facing Station view with yaw and tilt at 0°.');
  return {scene,text};
}

// A new, independently editable design. The two locked documents are read-only.
function ruby(master){
  const values={...master.scene.spec.values,'gauge.reading':38,'lamp.lens':'ruby',
    'lamp.power':.35,'materials.alloy':'copper'};
  const result=design(Buffer.from(json(P.create(values))));
  const delta=P.diff(master.scene.spec,result.scene.spec);
  assert.deepEqual(delta.values.map(d=>d.path).sort(),['gauge.reading','lamp.lens','lamp.power','materials.alloy']);
  return result;
}

async function loadMasters(){
  const result={};
  for(const light of names){
    const {scene,text}=design(read(path.join(destination,light+'.json')));
    const spec=scene.spec;
    assert.equal(scene.values['environment.id'],light==='window'?'parlour':'platform');
    assert.equal(spec.locks.length,22);
    assert.equal(spec.values['gauge.reading'],65);
    assert.equal(spec.values['lamp.lens'],'amber');
    assert.equal(spec.values['lamp.power'],.75);
    result[light]={scene,text};
  }
  const a=result.window.scene,b=result.platform.scene;
  assert.deepEqual(P.patch(a.spec,{'environment.id':'platform'}),b.spec);
  for(const key of ['instances','camera','seed','output'])assert.deepEqual(a[key],b[key]);
  return result;
}

function worker(job,script='library.trial.render'){

  const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const env={...process.env,PYTHONPATH:[root,path.join(work,'blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',TEMP:work,TMP:work,
    BLENDER_USER_RESOURCES:path.join(work,'user'),CUDA_CACHE_PATH:path.join(work,'cuda'),OPTIX_CACHE_PATH:path.join(work,'optix')};
  if(!job.checkOnly&&script==='library.trial.render')job.backend=require('./cycles.cjs').direct().backend;
  const r=spawnSync(python,['-B','-u','-m',script],{
    cwd:root,env,input:json(job),encoding:'utf8',maxBuffer:24*1024*1024,windowsHide:true
  });
  fs.writeFileSync(job.report+'.log',(r.stdout||'')+'\n'+(r.stderr||''));
  if(r.error)throw r.error;
  if(r.status!==0)throw Error('Blender stopped ('+r.status+'). '+(r.stdout||'').slice(-650)+'\n'+(r.stderr||'').slice(-2000));
  return JSON.parse(read(job.report));
}

function assertions(report,setting,master){
  const {scene,text}=master;
  assert.equal(report.sourceSHA256,sha(Buffer.from(text)));
  assert.equal(report.environment,scene.values['environment.id']);
  assert.equal(report.reading,scene.values['gauge.reading']);
  assert.equal(report.lens,scene.values['lamp.lens']);
  assert.equal(report.lampPower,scene.values['lamp.power']);
  assert.equal(report.seed,scene.seed);
  assert.equal(report.setting,setting);
  assert.deepEqual(report.assemblyCamera,scene.camera);
  assert.equal(report.contextCamera.projection,'perspective');
  for(const piece of scene.instances.slice(1))assert.deepEqual(report.mountsMm[piece.id],piece.transform.translationMm);
  assert(report.panel.pieces>20 && report.panel.vertices>1000);
  assert(report.contacts.length>=2 && report.contacts.every(c=>c.panelDistanceMm<=.005&&c.seatDistanceMm<=.005));
}

async function shot(master,setting,light,options){
  const {scene,text}=master;
  const {draft,checkOnly,pack,custom}=options;
  const id=options.variant?'ruby-'+setting:custom?'study-'+setting+'-'+sha(Buffer.from(text)).slice(0,12):stamp(setting,light);
  const target=path.join(sandbox,id+(checkOnly?'-check':draft?'-draft':''));
  const job={values:scene.values,instances:scene.instances,camera:scene.camera,seed:scene.seed,setting,document:text,
    width:draft?1152:1536, samples:draft?12:48,checkOnly,output:target+'.png',report:target+'.json'};
  if(pack&&setting===light)job.blend=target+'.blend';
  console.log('Assembling',id,checkOnly?'check':job.width+'px',job.blend?'with packed scene':'');
  const report=worker(job);
  assertions(report,setting,master);
  if(job.blend){
    assert(report.blendReopened);
    report.blendSHA256=sha(read(job.blend));
  }
  if(!checkOnly){
    const image=read(job.output);
    const meta=await sharp(image).metadata();
    assert.deepEqual([meta.width,meta.height,meta.format],[job.width,job.width*2/3,'png']);
    report.imageSHA256=sha(image);
  }
  write(job.report,json(report));
  if(custom)console.log('Study files:',target);
  console.log(id,report.objectsAdded,'context objects, seat distances in mm',report.contacts.map(c=>[c.panelDistanceMm,c.seatDistanceMm]),report.panel.meshDigest.slice(0,16));
  return report;
}

// Cycles adds the source path, date and run timings to PNG text chunks.
// Preserve the renderer's colour information and compressed pixels verbatim.
function withoutRunData(buffer){
  assert(buffer.subarray(0,8).equals(Buffer.from('89504e470d0a1a0a','hex')));
  const chunks=[buffer.subarray(0,8)];
  for(let offset=8;offset<buffer.length;){
    const end=offset+12+buffer.readUInt32BE(offset);
    assert(end<=buffer.length);
    const kind=buffer.toString('ascii',offset+4,offset+8);
    if(kind!=='tEXt')chunks.push(buffer.subarray(offset,end));
    offset=end;
  }
  return Buffer.concat(chunks);
}

async function publishShots(records,reports,variants){
  const files=new Map();
  for(const [id,report] of Object.entries(reports)){
    assert(/^(native|ruby)-(window|platform)(-(window|platform))?$/.test(id));
    const stem=path.join(sandbox,id);
    const image=read(stem+'.png');
    assert.equal(sha(image),report.imageSHA256);
    const clean=withoutRunData(image);
    const rgb=async bytes=>sha(await sharp(bytes).removeAlpha().raw().toBuffer());
    report.rgbSHA256=await rgb(clean);
    assert.equal(await rgb(image),report.rgbSHA256);
    report.imageSHA256=sha(clean);
    files.set(id+'.png',clean);
    if(report.blendSHA256){
      const job={original:stem+'.blend',portable:stem+'-portable.blend',report:stem+'-portable.json'};
      assert.equal(sha(read(job.original)),report.blendSHA256);
      report.packed=worker(job,'library.trial.portable').assets;
      const bytes=read(job.portable);
      report.blendSHA256=sha(bytes);
      files.set(id+'.blend',bytes);
    }
  }
  for(const name of names){
    const id='ruby-'+name;
    assert.equal(sha(Buffer.from(variants[id])),reports[id].sourceSHA256);
    files.set(id+'.json',variants[id]);
  }
  records['portable.py']=sha(read(path.join(nativeInput,'portable.py')));
  files.set('native.json',json({records,reports}));
  for(const [name,bytes] of files)write(path.join(destination,name),bytes);
}

async function main(){
  const flags=process.argv.slice(2);
  const has=x=>flags.includes(x);
  if(has('--help'))return console.log(usage);
  const option=flags.indexOf('--design');
  const custom=option!==-1;
  const file=custom?flags.splice(option,2)[1]:null;
  if(custom)assert(file && !file.startsWith('--'),'Expected --design FILE.json');
  const draft=has('--draft'),checkOnly=has('--check'),publish=has('--publish');
  const all=has('--cross')||publish;
  const pack=publish||has('--blend');
  const requested=names.filter(has);
  for(const a of flags)assert([...names,'--check','--draft','--blend','--publish','--cross'].includes(a),'Unknown option '+a);
  assert(!draft||!checkOnly,'Choose either --draft or --check.');
  assert(!custom||!all,'--design uses the saved light and cannot be combined with --publish or --cross.');
  assert(!publish||!(draft||checkOnly||requested.length),'Publish only the complete final set.');
  fs.mkdirSync(sandbox,{recursive:true});
  const authored=custom?design(read(file)):null;
  const masters=custom?null:await loadMasters();
  const reports={};
  const records=()=>Object.fromEntries(['render.py','window.py','railway.py'].map(file=>[file,sha(read(path.join(nativeInput,file)))]));
  const inputs=records();
  for (const setting of requested.length?requested:names){
    for (const light of all?[setting,...names.filter(n=>n!==setting)]:[setting]){
      reports[stamp(setting,light)]=await shot(authored||masters[light],setting,light,{draft,checkOnly,pack,custom});
    }
  }
  const shots=Object.values(reports);
  for(const r of shots.slice(1)){
    for(const k of ['panel','seed','assemblyCamera','contextCamera','mountsMm','mountsPx'])
      assert.deepEqual(r[k],shots[0][k],k+' changed across the trial');
  }
  if(publish){
    const variants={};
    for (const setting of names){
      const variant=ruby(masters[setting]);
      variants['ruby-'+setting]=variant.text;
      const alt=await shot(variant,setting,setting,{variant:true,checkOnly:false});
      const base=reports[stamp(setting,setting)];
      assert.notEqual(alt.panel.meshDigest,base.panel.meshDigest);
      for (const k of ['seed','environment','lightingPower','assemblyCamera','contextCamera','mountsMm','mountsPx','contacts','objectsAdded'])
        assert.deepEqual(alt[k],base[k],k+' changed when replacing the design');
      reports['ruby-'+setting]=alt;
    }
    assert.deepEqual(reports['ruby-window'].panel,reports['ruby-platform'].panel);
    assert.deepEqual(inputs,records(),'A setting changed during publication');
    await publishShots(inputs,reports,variants);
  }
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={stamp,assertions,loadMasters,design,ruby,publishShots,withoutRunData};
