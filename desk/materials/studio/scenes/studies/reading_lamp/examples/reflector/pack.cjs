'use strict';
// A separate proof folder. Existing images are immutable, even during publishing.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const source=require('./source.cjs');
const readings=require('./readings.cjs');
const brass=require('./brass.cjs');
const studio=path.resolve(__dirname,'../../../../..');
const sharp=require('node:module').createRequire(path.join(studio,'composer/package.json'))('sharp');
const work=path.join(studio,'.work/study-reading_lamp');
const evidence=path.join(__dirname,'evidence');
const journal=path.join(evidence,'measurements.json');
const folder=path.join(work,'reflector/plates');
const stock=path.resolve(__dirname,'../../evidence/fitting');
const sha=v=>crypto.createHash('sha256').update(v).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const id=/^[a-z0-9]+(?:-[a-z0-9]+)+$/;
sharp.concurrency(1);


function address(stem){
  assert(id.test(stem),stem);
  const old=stem.endsWith('-revised');
  const raw=old?path.join(work,'spring/plates'):folder;
  const file=path.join(old?stock:evidence,stem+'.webp');
  return {old,file,png:path.join(raw,stem+'.png'),info:path.join(raw,stem+'.json')};
}


async function save(stem){
  const {old,file,png,info}=address(stem);
  const record=read(info);
  assert.equal(record.name,stem);
  assert.equal(record.engine,'CYCLES');
  assert.equal(record.seed,23);
  assert.equal(record.ev,1);
  assert.equal(record.view,'AgX');
  assert.equal(record.look,'AgX - Medium High Contrast');
  assert.equal(record.device.backend,'CUDA');
  assert.equal(record.mode,'GPU');
  assert.equal(record.denoise,true);
  assert(record.registration.maxErrorPx<=.01);
  const bytes=fs.readFileSync(png);
  assert.equal(sha(bytes),record.pngSHA256);
  const image=await sharp(bytes).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(sha(image.data),record.rgbSHA256);
  assert.deepEqual([image.info.width,image.info.height],[record.width,record.height]);
  const out=await sharp(bytes).removeAlpha().webp({quality:95,effort:6,smartSubsample:true}).toBuffer();
  if(fs.existsSync(file))assert.equal(sha(fs.readFileSync(file)),sha(out),stem+' changed');
  else {
    assert(!old);
    fs.writeFileSync(file,out,{flag:'wx'});
  }
  const fixture=record.fixture,rig=structuredClone(fixture);
  if('Reading lamp' in rig.lights)rig.lights['Reading lamp'][2]=0;
  let compact={};
  if(!old)compact.family=source.check(record.sources);
  if(stem.includes('-part-')&&record.width===1608&&record.height===1140){
    compact.shoulderAndGlass=readings.sample(image.data);
    compact.brass=brass.read(await brass.image(bytes)).metrics;
  }
  if(!old)assert.equal(record.adaptive,false,stem+' should use fixed samples');
  if(record.linear){
    const stages=['Noisy','Clean','Glow',...(record.beam?['Panel','Lamp']:[])].sort();
    assert.deepEqual(Object.keys(record.linear).sort(),stages);
    assert.deepEqual(Object.keys(record.floatSHA256).sort(),stages);
    compact.linear={};
    for(const [k,v] of Object.entries(record.linear)){
      const exr=path.join(work,'reflector','linear',stem,k+'.exr');
      const digest=crypto.createHash('sha256');
      for await(const chunk of fs.createReadStream(exr))digest.update(chunk);
      assert.equal(digest.digest('hex'),record.floatSHA256[k],stem+' '+k+' pass changed');
      compact.linear[k]=Object.fromEntries(Object.entries(v).map(([name,s])=>
        [name,[s.n,...s.meanRGB,s.y,s.spread]]));
    }
    compact.floatFiles=record.floatSHA256;
  }
  return {...compact,width:record.width,height:record.height,engine:record.engine,renderer:record.blender,
          seed:record.seed,samples:record.samples,view:record.view,look:record.look,exposureEV:record.ev,
          denoise:record.denoise,backend:record.device.backend,
          bounces:record.bounces||[6,2,3,5],clamp:record.clamp??7,
          fixture:sha(JSON.stringify(fixture)),exceptPower:sha(JSON.stringify(rig)),
          gate:sha(JSON.stringify(record.registration)),maxErrorPx:record.registration.maxErrorPx,
          rect:record.rect,factor:record.factor,
          settings:record.settings,geometry:record.geometry,version:record.version||'fitting',variant:record.variant,
          source:record.sources?.sha256,beam:record.beam,linearMeter:!!record.linear,
          pngSHA256:sha(bytes),webpSHA256:sha(out)};
}


function compare(samples,a,b,allow=[]){
  assert(a in samples&&b in samples,a+' '+b);
  const fields=['width','height','engine','renderer','seed','samples','view','look','exposureEV',
                'denoise','backend','bounces','clamp','gate','settings'];
  fields.push(allow.includes('power')?'exceptPower':'fixture');
  for(const key of fields.filter(k=>!allow.includes(k)))
    assert.deepEqual(samples[a][key],samples[b][key],a+' '+b+' '+key);
}


async function check(book){
  const names=new Set(Object.keys(book.plates));
  for(const name of names){
    const sample=book.plates[name];
    const {file}=address(name);
    assert.equal(sha(fs.readFileSync(file)),sample.webpSHA256,name);
    const info=await sharp(file).metadata();
    assert.equal(info.format,'webp');
    assert.deepEqual([info.width,info.height],[sample.width,sample.height]);
    assert.deepEqual(sample.bounces,name.startsWith('deep-')?[16,8,8,12]:[6,2,3,5]);
    assert.equal(sample.clamp,7);
    if(sample.linearMeter){
      const stages=['Noisy','Clean','Glow',...(sample.beam?['Panel','Lamp']:[])].sort();
      assert.deepEqual(Object.keys(sample.floatFiles).sort(),stages);
      assert.deepEqual(Object.keys(sample.linear).sort(),stages);
      for(const stage of stages){
        assert(/^[a-f0-9]{64}$/.test(sample.floatFiles[stage]));
        for(const row of Object.values(sample.linear[stage])){
          assert(row.length===6&&row[0]>0&&row.every(Number.isFinite),name+' '+stage);
        }
      }
    }
    if(sample.beam)assert(['Sheet','Sheet.001'].includes(sample.beam.page));
    if(sample.source){
      const group=source.sets[sample.family];
      const signature=source.manifest(path.join(__dirname,'parts'),source.names(group));
      assert.equal(signature.sha256,sample.source);
    }
    if(sample.geometry){
      const g=sample.geometry;
      assert.equal(g.parts,sample.version==='fitting'?72:75);
      if(sample.settings.angleDeg===0){
        assert.deepEqual(g.bulb,[435,233,-67]);
        assert.deepEqual(g.shade,[440,230,-70]);
      }
      const on=name.startsWith('night-')||name.includes('-night-');
      assert.equal(g.values.bulb,on?18:0);
      assert(Math.abs(g.values.shade-(on?2.124:0))<.00001);
      assert.equal(g.panel,on?515000:0);
    }
  }
  for(const leaf of fs.readdirSync(evidence).filter(s=>s.endsWith('.webp')))
    assert(names.has(leaf.slice(0,-5)),leaf+' not indexed');
  for(const pair of book.pairs)compare(book.plates,...pair);
  console.log('Checked',names.size,'saved plates and',book.pairs.length,'matched pairs.');
}


async function main(){
  const [op,...stems]=process.argv.slice(2);
  if(op==='--audit'){
    const {pairs}=require('./data.js');
    const names=[...new Set(pairs.flatMap(([a,b])=>[a,b]))].sort();
    const plates={};
    for(const name of names){
      assert(fs.existsSync(address(name).file),'Missing WebP '+name);
      plates[name]=await save(name);
    }
    for(const pair of pairs)compare(plates,...pair);
    console.log('Verified',names.length,'native files with',pairs.length,'pair records.');
    return;
  }
  if(op==='--draft'){
    const list=stems.length?stems:fs.readdirSync(folder).filter(s=>s.endsWith('.json')).map(s=>s.slice(0,-5));
    for(const stem of list){
      if(fs.existsSync(address(stem).file))continue;
      const item=await save(stem);
      console.log(stem,item.width,item.height,item.samples,item.backend,item.source.slice(0,12));
    }
    return;
  }
  assert(!op||op==='--publish');
  if(op==='--publish'){
    const {pairs}=require('./data.js');
    const names=[...new Set(pairs.flatMap(([a,b])=>[a,b]))].sort();
    const plates={};
    for(const name of names)plates[name]=await save(name);
    const book={format:1,linearFields:['n','R','G','B','Y','sdY'],plates,pairs};
    await check(book);
    const payload=JSON.stringify(book,null,2)+'\n';
    if(fs.existsSync(journal))assert.equal(sha(fs.readFileSync(journal)),sha(payload),'Ledger already present');
    else fs.writeFileSync(journal,payload,{flag:'wx'});
  }else await check(read(journal));
}
module.exports={address,save,compare};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
