'use strict';
const assert=require('node:assert/strict');
const test=require('node:test');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const original=require('../trial/render.cjs');
const M=require('../model.js');
const E=require('./runner.cjs');
const digest=data=>crypto.createHash('sha256').update(data).digest('hex');
const geometry='b93df1f1992d716afe93c5d373b144f5a9873226e2f69676cc4bf851b4a4e934';

test('room entries and every subset produce stable, distinct paths',()=>{
  const keys=new Set();
  for(const doc of E.all()){
    for(const only of ['none','star-glass','reading-lamp','atlas','atlas,star-glass',
      'star-glass,reading-lamp','reading-lamp,atlas','all']){
      for(const draft of [true,false]){
        const dest=E.stem(doc,{only,draft});
        assert(!keys.has(dest));
        keys.add(dest);
        assert.equal(path.basename(dest),M.resolve(doc).frame);
        assert.notEqual(E.stem(doc,{only,draft,check:true}),dest);
        assert.notEqual(E.stem(doc,{only,draft,replay:{}}),dest);
      }
    }
  }
  assert.equal(keys.size,36*8*2);
  assert.deepEqual(E.selection('atlas,star-glass'),['star-glass','atlas']);
  assert.deepEqual(E.selection([]),[]);
  assert.equal(E.stem(M.create()),E.stem(M.create(),{only:['atlas','reading-lamp','star-glass']}));
});
test('CLI validates names and takes only fixed mood samples',()=>{
  const {doc,options}=E.parseArgs(['00:00','on','--draft','--cache','--only','atlas,reading-lamp','--threads','4']);
  assert.equal(M.resolve(doc).frame,'0000-on');
  assert.equal(options.threads,4);
  assert(options.draft&&options.cache);
  assert.deepEqual(options.only,['reading-lamp','atlas']);
  for(const input of [['--only','../..'],['--only','atlas,atlas'],['--only','none,atlas'],
    ['--only',''],['--only','all','--only','none'],['--threads','2.1'],['--threads','9'],
    ['--threads','0'],['00:01'],['06:15','yes'],['--check','--check'],['--extra'],
    ['--draft','--replay','source.json']])assert.throws(()=>E.parseArgs(input));
});

test('selected nested builds have identical revisions in isolation and in the full room',t=>{
  t.mock.method(original,'fingerprint',()=>digest('stand-in for prepared stock'));
  const plan=only=>E.planFor(M.create(),{only});
  const full=plan('all'), base=path.resolve(__dirname,'../studies');
  const get=fs.readFileSync;
  let changed;
  t.mock.method(fs,'readFileSync',(p,...args)=>{
    const data=get(p,...args);
    return p===changed?Buffer.concat([data,Buffer.from('\n# changed')]):data;
  });
  for(const [id,directory,example] of [['star-glass','star_glass','vitreous'],['reading-lamp','reading_lamp','fitting']]){
    const revision=full.sources.revisions[id];
    assert.deepEqual(plan(id).sources.revisions,{[id]:revision});
    assert(Object.hasOwn(revision.files,'study.py'));
    assert(Object.hasOwn(revision.files,'examples/'+example+'/study.py'));
    for(const file of Object.keys(revision.files)){
      changed=path.join(base,directory,file);
      assert.notEqual(plan(id).sources.revisions[id].sha256,revision.sha256,file);
    }
    for(const file of ['proof.py','density.py','finish.py','check.py','render.py',
                       'examples/'+example+'/check.py','examples/'+example+'/render.py']){
      changed=path.join(base,directory,file);
      assert.deepEqual(plan(id).sources.revisions[id],revision,file);
    }
  }
});

test('only the atlas fit report can change independently of the model inputs',t=>{
  const dir=path.resolve(__dirname,'../studies/atlas');
  const files={'study.py':'stable','measurements.json':'old fit','stock.json':'paper',
    'parameters/measurements.json':'authored dimensions'};
  const list=fs.readdirSync,read=fs.readFileSync;
  t.mock.method(original,'fingerprint',()=>digest('stand-in for prepared stock'));
  t.mock.method(fs,'readdirSync',(p,...args)=>typeof p==='string'&&path.resolve(p)===dir?Object.keys(files):list(p,...args));
  t.mock.method(fs,'readFileSync',(p,...args)=>{
    const key=typeof p==='string'?path.relative(dir,p).split(path.sep).join('/'):'';
    return Object.hasOwn(files,key)?Buffer.from(files[key]):read(p,...args);
  });
  const plan=()=>E.planFor(M.create(),{only:'atlas'});
  const before=plan();
  assert.deepEqual(Object.keys(before.sources.revisions.atlas.files),['parameters/measurements.json','stock.json','study.py']);
  files['measurements.json']='new fit report';
  assert.equal(plan().sourceSHA256,before.sourceSHA256);
  for(const key of ['parameters/measurements.json','stock.json','study.py']){
    const previous=files[key];
    files[key]+=' changed';
    assert.notEqual(plan().sourceSHA256,before.sourceSHA256);
    files[key]=previous;
  }
});

test('plan preserves original clocks, locks, full-size settings and canonical render inputs',t=>{
  t.mock.method(original,'fingerprint',()=>digest('stand-in for prepared stock'));
  const opts={only:'none',threads:2};
  for(const input of E.all()){
    const doc=M.lock(input,'mood.time',true);
    const plan=E.planFor(doc,opts);
    assert.deepEqual(plan.document,doc);
    assert.deepEqual(plan.rig,M.resolve(input).rig);
    assert.deepEqual(plan,JSON.parse(JSON.stringify(plan)));
    assert.equal(plan.samples,28);
    assert.equal(plan.width,1664);
    assert.deepEqual(plan.encoder.options,{quality:93,effort:6,smartSubsample:true});
    assert.equal(plan.sources.original,original.fingerprint());
  }
});

test('cache validates the report, image bytes, pixel digest and locked camera without Blender',async t=>{
  t.mock.method(original,'fingerprint',()=>digest('stand-in for prepared stock'));
  const base=path.resolve(__dirname,'../../.work/star-edition');
  fs.mkdirSync(base,{recursive:true});
  const dir=fs.mkdtempSync(path.join(base,'cache-test-'));
  const file=path.join(dir,'sample');
  t.after(()=>{
    for(const ext of ['.webp','.png','.json'])if(fs.existsSync(file+ext))fs.unlinkSync(file+ext);
    fs.rmdirSync(dir);
  });
  const doc=M.create(),plan=E.planFor(doc,{only:'none',draft:true});
  const png=await sharp({create:{width:960,height:540,channels:3,background:'#124856'}}).png().toBuffer();
  const raw=await sharp(png).removeAlpha().raw().toBuffer();
  const webp=await sharp(png).webp(plan.encoder.options).toBuffer();
  fs.writeFileSync(file+'.png',png);
  fs.writeFileSync(file+'.webp',webp);
  const fixed={seed:23,eyeMm:[0,310,1200],exposureEV:1,transform:'AgX',look:'AgX - Medium High Contrast',
    geometrySHA256:geometry,lensMm:37.679424,shiftY:-.1018242,lampSaucerClearanceMm:22.7693,
    contacts:Array.from({length:6},()=>({points:4,maxAbsGapMm:2e-7}))};
  const device={backend:'CPU',name:'CPU',...require('./device.cjs').drivers()};
  const body={...plan,device,fixed,renderer:'5.2.6 LTS',buildHash:'mock',defaults:{},libraries:{},
    pngSHA256:digest(png),rgbSHA256:digest(raw),webpSHA256:digest(webp)};
  const seal=report=>({...report,reportSHA256:digest(JSON.stringify(report))});
  const report=seal(body);
  const save=r=>fs.writeFileSync(file+'.json',JSON.stringify(r));
  save(report);
  assert.deepEqual(await E.readCache(file,plan,false),report);
  const replay=E.parseArgs(['--replay',file+'.json','--check']);
  assert.deepEqual(replay.doc,doc);
  assert.deepEqual(replay.options.replay,report);
  assert.throws(()=>E.verify({...report,defaults:{malformed:1}},plan),/digest differs/);
  assert.throws(()=>E.verify(report,{...plan,threads:5}),/threads/);
  assert.throws(()=>E.verify(report,{...plan,device:{...device,backend:'CUDA',name:'Other GPU'}}),/device/);
  assert.throws(()=>E.verify(seal({...body,device:undefined}),plan),/Missing device/);
  assert.throws(()=>E.verify(seal({...body,fixed:{...fixed,lensMm:32}}),plan));
  save(seal({...body,rgbSHA256:digest(webp)}));
  await assert.rejects(E.readCache(file,plan,false),/Pixel digest/);
  save(report);
  fs.writeFileSync(file+'.webp','truncated');
  await assert.rejects(E.readCache(file,plan,false),/WebP digest/);
  fs.writeFileSync(file+'.png','truncated');
  await assert.rejects(E.readCache(file,plan,false),/PNG digest/);
});
