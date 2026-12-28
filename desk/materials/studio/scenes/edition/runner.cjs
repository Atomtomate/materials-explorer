#!/usr/bin/env node
'use strict';
// A source-only comparison runner. Inputs are ordinary room designs. A subset
// of studied builders is an experimental condition, never a new room model.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {spawnSync}=require('node:child_process');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const {withoutRunData}=require('../../composer/scene-trial.cjs');
const M=require('../model.js');
const original=require('../trial/render.cjs');
const devices=require('./device.cjs');
const root=path.resolve(__dirname,'../..');
const base=path.join(root,'.work','star-edition');
const ids=['star-glass','reading-lamp','atlas'];
const baseline='b93df1f1992d716afe93c5d373b144f5a9873226e2f69676cc4bf851b4a4e934';
const profiles={draft:{width:960,samples:10},final:{width:1664,samples:28}};
const webp={quality:93,effort:6,smartSubsample:true};
const hash=data=>crypto.createHash('sha256').update(data).digest('hex');
const digest=obj=>hash(JSON.stringify(obj));
const json=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const usage='node scenes/edition/runner.cjs [HH:MM [auto|on|off]] [--only none|all|star-glass,reading-lamp,atlas] '+
  '[--check] [--draft] [--threads 1..8] [--cache]\n'+
  'node scenes/edition/runner.cjs --replay REPORT.json [--check]';

function selection(only='all'){
  if(only==='all')return ids.slice();
  if(only==='none')return [];
  const list=typeof only==='string'?only.split(','):only;
  if(!Array.isArray(list)||list.some(id=>!ids.includes(id))||new Set(list).size!==list.length)
    throw Error('Choose a unique list of '+ids.join(', ')+', all or none.');
  return ids.filter(id=>list.includes(id));
}
function folder(only){
  return only.length===ids.length?'all':only.join('+')||'none';
}
function stem(doc,{only,draft=false,check=false,replay=null}={}){
  const frame=M.resolve(doc).frame;
  return path.join(base,folder(selection(only)),draft?'draft':'final',replay?'replay':'',check?'check':'',frame);
}

function source(relative){
  const bytes=fs.readFileSync(path.join(root,relative));
  return hash(/\.(py|cjs|js|json)$/.test(relative)?bytes.toString('utf8').replace(/\r\n/g,'\n'):bytes);
}
function revision(id){
  const prefix='scenes/studies/'+id.replaceAll('-','_')+'/';
  const directory=path.join(root,prefix);
  if(!fs.existsSync(path.join(directory,'study.py')))throw Error('Missing '+prefix+'study.py');
  // Exclude the standalone viewer and its comparisons. Include the geometry,
  // optional local data inputs and any typefaces used in the actual edition.
  // Only dependencies loaded by the selected default builds belong here.
  // The live geometry census checks these against the actual Python imports.
  const modules={
    'star-glass':[
      'celestial','enamel','glaze','lettering','machined','optics','parts','study','trunnion',
      ...['form','reading','seats','silver','study','trims'].map(name=>'examples/vitreous/'+name)
    ],
    'reading-lamp':[
      'forming','glaze','machining','spindle','study','surfaces',
      ...['__init__','arch','barrel','caps','die','drawing','drum','enamelling','engraving',
        'graduations','hardware','laminate','metal','optics','pedestal','poise','shoulder',
        'study','sweep','touch','trial','turning','vitreous'].map(name=>'examples/fitting/'+name)
    ]
  }[id];
  const inputs=modules?modules.map(name=>name+'.py').sort():fs.readdirSync(directory,{recursive:true}).map(s=>s.replaceAll('\\','/'))
    // The atlas writes its fit results here after a build. Other JSON files
    // remain inputs so that any change to an authored definition invalidates the batch.
    .filter(s=>id!=='atlas'||s!=='measurements.json')
    .filter(s=>!/(^|\/)(?:__pycache__|qa|renders|examples|evidence|proofs|frames)\//.test(s))
    .filter(s=>!/(^|\/)(?:render|check(?:_\w+)?|test_\w+|fit|readings)\.py$/.test(s))
    .filter(s=>/\.(?:py|json|ttf|otf|svg|png|exr|jpg|tif|csv)$/i.test(s)).sort();
  const files=Object.fromEntries(inputs.map(s=>[s,source(prefix+s)]));
  return {sha256:digest(files),files};
}
function fingerprints(only){
  const inputs={
    original:original.fingerprint(),
    worker:source('scenes/edition/render.py'),
    runner:source('scenes/edition/runner.cjs'),
    supports:source('library/components/host_qa.py'),
    coordinates:source('library/components/test_gauge.py'),
    machining:source('library/components/machining.py'),
    ...(only.some(id=>id==='atlas'||id==='star-glass')?
      {cinzel:source('../../../assets/games/wow/fonts/Cinzel.ttf')}:{}),
    revisions:Object.fromEntries(only.map(id=>[id,revision(id)]))
  };
  return {sources:inputs,sourceSHA256:digest(inputs)};
}
function planFor(doc,{only='all',draft=false,threads=2}={}){
  if(typeof draft!=='boolean'||!Number.isInteger(threads)||threads<1||threads>8)throw Error('Expected a draft flag and 1 to 8 threads.');
  const {spec,room,rig,frame}=M.resolve(doc),profile=draft?'draft':'final';
  const {sharp:version,vips,webp:codec}=sharp.versions;
  const chosen=selection(only);
  return {document:spec,room,frame,rig,only:chosen,...fingerprints(chosen),
    profile,...profiles[profile],threads,encoder:{sharp:version,vips,webp:codec,options:webp}};
}

function native(plan,check,output){
  const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const env={...process.env,PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',PYTHONHASHSEED:'0',
    PYTHONPATH:[root,path.join(root,'.work','blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    TEMP:base,TMP:base,BLENDER_USER_RESOURCES:path.join(base,'user')};
  const job={...plan,check,output};
  const run=spawnSync(python,[...devices.flags(env,plan.device),'-m','scenes.edition.render'],{
    cwd:root,env,input:JSON.stringify(job),encoding:'utf8',windowsHide:true,maxBuffer:8*1024*1024});
  if(run.error)throw run.error;
  const line=run.stdout.split(/\r?\n/).find(s=>s.startsWith('EDITION '));
  if(!line||run.status!==0)throw Error('Could not render '+plan.frame+'\n'+run.stdout.slice(-600)+'\n'+run.stderr.slice(-2600));
  if(!check)devices.confirm(run.stdout,plan.device,run.stderr);
  return JSON.parse(line.slice('EDITION '.length));
}

function verifyScene(report,plan){
  const f=report.fixed;
  assert.match(report.renderer,/^5\.2\./,'Unexpected Blender version');
  assert.equal(typeof report.buildHash,'string');
  assert.match(f.geometrySHA256,/^[a-f0-9]{64}$/);
  if(!plan.only.length)assert.equal(f.geometrySHA256,baseline,'Original geometry changed');
  else assert.notEqual(f.geometrySHA256,baseline,'Selected builders left the original geometry unchanged');
  assert.deepEqual(Object.keys(report.defaults),plan.only,'Wrong study selection');
  assert.equal(f.seed,plan.room.seed);
  assert.equal(f.exposureEV,plan.room.camera.exposureEV);
  assert.deepEqual(f.eyeMm,plan.room.camera.eyeMm);
  assert.equal(f.transform,'AgX');
  assert.equal(f.look,'AgX - Medium High Contrast');
  const {horizontalGateMm,gatePx,focalPx,horizonPx}=plan.room.camera;
  assert(Math.abs(f.lensMm-horizontalGateMm*focalPx/gatePx[0])<.00001);
  assert(Math.abs(f.shiftY-(horizonPx-gatePx[1]*.5)/gatePx[0])<.000001);
  assert.equal(Object.keys(f.contacts).length,6);
  assert(Object.values(f.contacts).every(c=>c.points>0&&c.maxAbsGapMm<.005));
  assert(f.lampSaucerClearanceMm>0);
}
function verify(report,plan,check=false){
  const {reportSHA256,...body}=report;
  assert.equal(digest(body),reportSHA256,'Edition report digest differs');
  if(!check)devices.required(report);
  for(const key of Object.keys(plan))assert.deepEqual(report[key],plan[key],'Edition mismatch in '+key);
  verifyScene(report,plan);
  if(!check)for(const name of ['pngSHA256','rgbSHA256','webpSHA256'])
    assert.match(report[name]||'',/^[a-f0-9]{64}$/,'Expected a rendered image with '+name);
}
async function pixels(png,plan){
  const {info,data}=await sharp(png).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.width,plan.width);
  assert.equal(info.height,plan.width*9/16);
  assert.equal(info.channels,3);
  return hash(data);
}
async function readCache(prefix,plan,check){
  const report=json(prefix+'.json');
  verify(report,plan,check);
  if(!check){
    const png=fs.readFileSync(prefix+'.png');
    assert.equal(hash(png),report.pngSHA256,'PNG digest differs');
    assert.equal(hash(fs.readFileSync(prefix+'.webp')),report.webpSHA256,'WebP digest differs');
    assert.equal(await pixels(png,plan),report.rgbSHA256,'Pixel digest differs');
  }
  return report;
}

// Guard asynchronous encoding as well as native rendering. Only this process
// may replace its temporary output or release its own lock.
async function serial(work){
  fs.mkdirSync(base,{recursive:true});
  const lock=path.join(base,'render.lock');
  try{fs.writeFileSync(lock,String(process.pid),{flag:'wx'});}
  catch(error){
    if(error.code==='EEXIST')throw Error('An edition worker holds '+lock+' (process '+fs.readFileSync(lock,'utf8')+').');
    throw error;
  }
  try{return await work();}
  finally{fs.unlinkSync(lock);}
}

async function render(doc,options={}){
  const {check=false,cache=false,replay=null}=options;
  if(cache&&replay)throw Error('Replays always measure the scene again. Omit --cache.');
  const plan=planFor(doc,options),prefix=stem(doc,options);
  if(!check)plan.device=options.device?devices.current(options.device):devices.select();
  if(replay)verify(replay,plan,check);
  return serial(async()=>{
    fs.mkdirSync(path.dirname(prefix),{recursive:true});
    if(cache&&fs.existsSync(prefix+'.json')){
      try{return await readCache(prefix,plan,check);}
      catch(error){console.warn('Rebuilding stale or damaged edition '+plan.frame+'. '+error.message.split('\n')[0]);}
    }
    const temp=prefix+'.'+process.pid+'.tmp';
    const files=check?['.json']:['.png','.webp','.json'];
    try{
      const measured=native(plan,check,temp+'.png');
      verifyScene(measured,plan);
      const report={...plan,...measured};
      if(replay){
        for(const key of ['renderer','buildHash','libraries','fixed','defaults'])
          assert.deepEqual(report[key],replay[key],'Replay mismatch in '+key);
      }
      if(!check){
        const png=withoutRunData(fs.readFileSync(temp+'.png'));
        const encoded=await sharp(png).webp(webp).toBuffer();
        report.pngSHA256=hash(png);
        report.rgbSHA256=await pixels(png,plan);
        report.webpSHA256=hash(encoded);
        if(replay){
          for(const key of ['pngSHA256','rgbSHA256','webpSHA256'])
            assert.equal(report[key],replay[key],'Fresh replay differs in '+key);
        }
        fs.writeFileSync(temp+'.png',png);
        fs.writeFileSync(temp+'.webp',encoded);
      }
      assert.equal(fingerprints(plan.only).sourceSHA256,plan.sourceSHA256,'Edition changed during rendering. Retry this frame.');
      report.reportSHA256=digest(report);
      fs.writeFileSync(temp+'.json',JSON.stringify(report,null,2)+'\n');
      // Commit the report last. A partial write cannot masquerade as a valid cached frame.
      devices.protect(prefix,files,plan.device);
      for(const ext of files)fs.renameSync(temp+ext,prefix+ext);
      return report;
    }finally{
      for(const ext of files)if(fs.existsSync(temp+ext))fs.unlinkSync(temp+ext);
    }
  });
}

function parseArgs(args){
  const values={},positionals=[];
  for(let i=0;i<args.length;i++){
    const token=args[i];
    if(!token.startsWith('--')){positionals.push(token);continue;}
    const name=token.slice(2);
    if(Object.hasOwn(values,name))throw Error('Repeated '+token);
    if(['cache','draft','check'].includes(name))values[name]=true;
    else if(['only','threads','replay'].includes(name)&&args[i+1]&&!args[i+1].startsWith('--'))values[name]=args[++i];
    else throw Error('Invalid argument '+token+'\n'+usage);
  }
  if(values.replay){
    if(positionals.length||Object.keys(values).some(k=>!['replay','check'].includes(k)))throw Error(usage);
    const replay=json(values.replay);
    return {doc:M.parse(replay.document),options:{only:replay.only,draft:replay.profile==='draft',threads:replay.threads,
      check:!!values.check,replay}};
  }
  if(positionals.length>2)throw Error(usage);
  if(values.threads&&!/^[1-8]$/.test(values.threads))throw Error('Use an integer thread count from 1 to 8.');
  const doc=M.create(...positionals);
  return {doc,options:{only:selection(values.only),draft:!!values.draft,check:!!values.check,
    threads:Number(values.threads??2),cache:!!values.cache}};
}
async function main(args){
  if(args.length===1&&['help','--help'].includes(args[0]))return console.log(usage);
  const {doc,options}=parseArgs(args);
  const report=await render(doc,options);
  console.log(JSON.stringify({report:stem(doc,options)+'.json',frame:report.frame,only:report.only,
    profile:report.profile,fixed:report.fixed,rgbSHA256:report.rgbSHA256,webpSHA256:report.webpSHA256,
    ...(report.device?{device:devices.validate(report.device)}:{}),
    verifiedReplay:!!options.replay},null,2));
}
if(require.main===module)main(process.argv.slice(2)).catch(error=>{console.error(error.message);process.exitCode=1;});
module.exports={render,stem,all:original.all,selection,parseArgs,planFor,verify,readCache};
module.exports.select=devices.select;
