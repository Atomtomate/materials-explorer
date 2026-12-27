#!/usr/bin/env node
'use strict';
// Local placement experiment. No publication, editor mutations or saved .blends.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const sharp=require('sharp');
const {root,work,sha,write}=require('./store.cjs');
const {withoutRunData}=require('./scene-trial.cjs');
const I=require('../library/scenes/engine.js');
const fixture=require('../library/trial/bench.json');
const names=['high-left','high-right','low-left','low-right','high-left-bare','high-right-bare'];
const usage=[
  'node composer/bench-trial.cjs [--draft] [--check] [SHOT ...]',
  'node composer/bench-trial.cjs --replay REPORT.json [--check]',
  'SHOT is one of '+names.join(', ')+'. Omit SHOT to run all six.',
  'Output in .work/bench, with draft/, check/ and replay/ for those modes.',
  '--check measures geometry, visibility and lighting without rendering.',
  '--replay validates a saved report and its editable source against the installed fixture.'
].join('\n');

function master(){
  const bytes=fs.readFileSync(path.join(root,fixture.source));
  const spec=I.parse(bytes.toString('utf8'));
  assert.deepEqual(spec,JSON.parse(bytes));
  const scene=I.resolve(spec);
  assert.deepEqual(I.resolve(I.fromHash(I.link(spec).slice('index.html'.length))),scene);
  assert.equal(scene.values['scene.host'],'cuff');
  assert.equal(scene.values['gauge.reading'],65);
  assert.equal(scene.seed,23);
  const attempts={'materials.alloy':'nickel','materials.leather':'forest','gauge.alloy':'copper'};
  assert.deepEqual(spec.locks,Object.keys(attempts));
  for(const [key,value] of Object.entries(attempts)){
    assert.throws(()=>I.patch(spec,{[key]:value,'gauge.reading':80}),e=>e.issue.code==='LOCKED');
  }
  assert.deepEqual(I.resolve(spec),scene);
  return {scene,sourceSHA256:sha(bytes)};
}

function build(job){
  const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const env={...process.env,PYTHONPATH:[root,path.join(work,'blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',TEMP:work,TMP:work,BLENDER_USER_RESOURCES:path.join(work,'user')};
  const result=spawnSync(python,['-B','-u','-m','library.trial.bench'],{
    cwd:root,env,input:JSON.stringify(job),encoding:'utf8',windowsHide:true,maxBuffer:4*1024*1024
  });
  if(result.error)throw result.error;
  const line=result.stdout.split(/\r?\n/).find(s=>s.startsWith('BENCH '));
  if(!line||result.status!==0)throw Error('Bench check failed. '+result.stdout.slice(-600)+'\n'+result.stderr.slice(-1800));
  return JSON.parse(line.slice(6));
}

async function strip(file,report){
  const raw=fs.readFileSync(file);
  const png=withoutRunData(raw);
  const {width,height}=await sharp(png).metadata();
  assert.equal(width,report.width);
  assert.equal(height,report.height);
  assert((await sharp(raw).raw().toBuffer()).equals(await sharp(png).raw().toBuffer()));
  write(file,png);
  return sha(png);
}

async function shot(id,source,options){
  const {scene,sourceSHA256}=source;
  const {draft,checkOnly,replay}=options;
  const [view,light,suffix]=id.split('-');
  const bare=suffix==='bare';
  const base={id,view,light,bare,source:fixture.source,sourceSHA256,document:scene.spec,
    setting:fixture.setting,placement:fixture.placement,quality:draft?'draft':'final'};
  const profile=fixture[base.quality],plan=fixture.views[view];
  const target=path.join(work,'bench',checkOnly?'check':replay?'replay':draft?'draft':'',id);
  if(replay){
    for(const [k,v] of Object.entries(base))assert.deepEqual(replay[k],v,k+' differs from the saved fixture');
    for(const [k,v] of Object.entries(plan))assert.deepEqual(replay.contextCamera[k],v,k+' differs from the saved view');
    assert.equal(replay.width,profile.width);
    assert.equal(replay.samples,profile.samples);
  }
  fs.mkdirSync(path.dirname(target),{recursive:true});
  console.log(checkOnly?'Checking':'Rendering',id,profile.width+'px',profile.samples+' spp');
  const output=target+'.png';
  const {values,instances,camera,seed}=replay?I.resolve(replay.document):scene;
  const inputs=replay?Object.fromEntries(Object.keys(plan).map(k=>[k,replay.contextCamera[k]])):plan;
  const measured=build({values,instances,camera,seed,placement:replay?.placement??base.placement,plan:inputs,
    view,light,bare,output,checkOnly,...profile,
    ...(!checkOnly||replay?{backend:replay?.renderer?.device??require('./cycles.cjs').direct().backend}:{})});
  const report={...base,...measured};
  assert.equal(report.width,profile.width);
  assert.equal(report.height,profile.width*2/3);
  assert.equal(report.samples,profile.samples);
  assert.equal(report.seed,seed);
  assert.equal(report.reading,values['gauge.reading']);
  assert.deepEqual(report.assemblyCamera,camera);
  assert.deepEqual(report.assembly.mountMm,base.placement.translationMm);
  assert.equal(report.assembly.gaugeContacts,453);
  assert.equal(report.contacts.length,4);
  assert.equal(report.lighting.id,light);
  assert(report.projection.visibilityRays>0&&report.projection.wood.length===(view==='high'?3:0));
  if(replay){
    const {imageSHA256,...expected}=replay;
    assert.deepEqual(report,expected,'Saved and measured bench reports differ');
  }
  if(!checkOnly){
    report.imageSHA256=await strip(output,report);
    if(replay?.imageSHA256)console.log(report.imageSHA256===replay.imageSHA256?'Identical PNG':'PNG differs, measurements agree.');
  }
  write(target+'.json',JSON.stringify(report,null,2)+'\n');
  console.log('Verified',path.relative(root,target)+'.json');
  return report;
}

async function main(args){
  if(args.includes('--help'))return console.log(usage);
  const index=args.indexOf('--replay');
  const file=index<0?null:args.splice(index,2)[1];
  if(index>=0)assert(file&&!file.startsWith('--'),'Expected --replay REPORT.json');
  const replay=file?JSON.parse(fs.readFileSync(file,'utf8')):null;
  if(file)assert(replay?.id&&names.includes(replay.id),'Expected a saved cuff bench report.');
  const checkOnly=args.includes('--check'),draft=args.includes('--draft')||replay?.quality==='draft';
  const ids=args.filter(x=>x!=='--check'&&x!=='--draft');
  if(replay){
    assert(!ids.length&&!args.includes('--draft'),'Replay infers the shot and quality from its report.');
    ids.push(replay.id);
  }
  assert(ids.every(x=>names.includes(x))&&new Set(ids).size===ids.length,usage);
  const source=master(),reports=[];
  for(const id of ids.length?ids:names){
    const next=await shot(id,source,{draft,checkOnly,replay});
    for(const prior of reports){
      const fixed=['assembly','contacts','support','placement','document','assemblyCamera','renderer','seed'];
      if(next.view===prior.view)fixed.push('contextCamera','projection');
      if(next.light===prior.light)fixed.push('lighting');
      for(const k of fixed)assert.deepEqual(next[k],prior[k],k+' changed across the comparison');
      if(!checkOnly)assert.notEqual(next.imageSHA256,prior.imageSHA256);
    }
    reports.push(next);
  }
  assert.deepEqual(master(),source,'Original design changed during replay');
}

if(require.main===module)main(process.argv.slice(2)).catch(e=>{console.error(e);process.exitCode=1;});
