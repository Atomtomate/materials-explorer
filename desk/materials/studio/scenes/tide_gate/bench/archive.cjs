'use strict';
// Archive only inspected exposures. The editable .blends, per-light EXRs and
// raw sample files stay beside the source renders, outside the reading copy.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const guide=require('../guide.js');
const compares=require('./comparisons.cjs');
const lanterns=require('./lanterns.cjs');
const {workshop}=require('./workshop.cjs');
const {digest,contributions}=require('./layers.cjs');
const {bind}=require('../../../concepts/transport/bench/portable.cjs');
const source=path.resolve(__dirname,'..');
const scripts=['guide.js','review.js','desk.js','lookout.js'];
const styles=['lookout.css'];
const read=(dir,name)=>fs.readFileSync(path.resolve(dir,name));
const data=(dir,name)=>JSON.parse(read(dir,name));
const mkdir=dir=>fs.mkdirSync(dir,{recursive:true});
const write=(dir,file,bytes)=>{mkdir(path.dirname(path.resolve(dir,file)));fs.writeFileSync(path.resolve(dir,file),bytes);};
const days=Object.keys(guide.watches);
const channels=guide.circuits.map(a=>a[0]);
const brief=o=>Object.fromEntries(['view','lights','size','device','version','samples','seed','exposure','volumeBounces','objects','faces','natural'].map(k=>[k,o[k]]));

function report(id,strict){
  const r=data(source,id+'/report.json');
  assert.equal(id,r.id);
  if(strict)assert(r.status==='verified'&&r.ready===true,'Unverified study '+id);
  for(const key of ['title','control','field','held','result','limits','next']) assert(r[key]?.trim(),id+' '+key);
  assert(r.plates.length>=2&&r.sources.length>0);
  for(const ref of r.sources){
    assert(ref.title&&ref.use&&new URL(ref.url).protocol==='https:',id+' reference');
  }
  return r;
}

function checkMix(dir,tag){
  const off=data(dir,tag+'-unlit.json');
  assert.deepEqual(off.lamps,[]);
  for(const key of channels) assert.equal(off.reference.stats[key].maxY,0,key);
  return off.displayCodeErrors;
}

async function native(root,stage,draft=false,extra=[]){
  const dir=path.resolve(root,stage),light=path.join(dir,draft?'draft':'layers');
  const bundle=data(light,'meters.json');
  assert.equal(!!bundle.preview,draft);
  const output={draft,plates:{},main:{},studies:{},pairs:[],light:bundle,source:{}};
  const add=async(key,href,bytes,original)=>{
    assert(!output.plates[key],'Duplicate frame '+key);
    assert(!href.includes('..')&&href.endsWith('.webp'));
    const {width,height,format}=await sharp(bytes).metadata();
    assert.equal(format,'webp');
    output.plates[key]={href,width,height,bytes:bytes.length,sha256:digest(bytes),
      ...(original?{source:digest(original)}:{})};
  };
  const photos=[];
  async function photo(key,folder,name,width=2560){
    const original=read(folder,name);
    const bytes=await sharp(original).resize({width,withoutEnlargement:true})
      .webp({quality:93,smartSubsample:true,lossless:key.startsWith('globe-')||key.startsWith('manifold-'),effort:6}).toBuffer();
    const href='plates/'+key+'.webp';
    await add(key,href,bytes,original);
    photos.push([href,bytes]);
  }
  let locked;
  for(const mood of days) {
    const meta=data(dir,mood+'.json');
    assert.equal(meta.mood,mood);
    assert.deepEqual(Object.keys(meta.lights),channels);
    assert(meta.exposure===0&&meta.view==='inlet');
    const fixed=['source','device','size','seed','samples','version','volumeBounces','camera','clampIndirect','fit','fittings','craft'];
    if(locked)for(const p of fixed)assert.deepEqual(meta[p],locked[p],mood+' '+p);
    else locked=meta;
    assert.equal(meta.files[mood+'.png'],digest(read(dir,mood+'.png')));
    for(const key of channels) assert.equal(meta.lights[key],mood!=='day');
    await photo(mood,dir,mood+'.png');
    await photo(mood+'-art',source,'art/'+mood+'.png');
    const entry=output.main[mood]=brief(meta);
    if(mood==='day'){
      entry.passes=contributions(dir,mood,meta);
      for(const key of channels)assert.equal(entry.passes.stats[key].maxY,0);
    }else{
      const stats=bundle.stats[mood];
      assert(stats&&stats.meanResidual<1e-5);
      if(!draft){
        assert(stats.preview.meanDisplayDelta<3&&stats.preview.p95DisplayDelta<12);
        entry.check=checkMix(light,mood);
        const off=data(dir,mood+'-unlit.json');
        for(const p of fixed)assert.deepEqual(meta[p],off[p]);
        assert.equal(digest(read(dir,mood+'-unlit.png')),off.files[mood+'-unlit.png']);
        await photo(mood+'-unlit',dir,mood+'-unlit.png');
        entry.naturalFrame=mood+'-unlit';
      }
      entry.passes=stats;
    }
  }
  output.source=locked.source;
  for(const key of ['first-light','water-and-glass'])await photo(key,source,'art/'+key+'.png');
  for(const [id,g] of Object.entries(guide.stops)){
    const r=report(id,!draft);
    const plates=[];
    for(const p of r.plates){
      assert(/^plates\/[\w./-]+\.webp$/.test(p.file)&&!p.file.includes('..'));
      const key=id+'/'+path.basename(p.file,'.webp'),href=id+'/'+p.file;
      await add(key,href,read(source,href));
      plates.push({key,label:p.label});
    }
    const names=plates.map(x=>x.key.slice(id.length+1));
    for(const code of [g.tile,...g.start]) assert(names.includes(code),id+' default '+code);
    output.studies[id]={...r,plates,hash:digest(read(source,id+'/report.json'))};
  }
  const addPair=async(tag,pair)=>{
    const {folder,controls,labels}=pair;
    assert(/^[a-z0-9-]+$/.test(tag));
    for(let i=0;i<controls.length;i++){
      await photo(tag+'-'+i,path.resolve(root,folder),controls[i]+'.png');
    }
    assert.equal(controls.length,labels.length);
    output.pairs.push({tag,...pair});
  };
  const locker=path.join(root,'hatch-3');
  if(fs.existsSync(path.join(locker,'dawn-closed.png'))){
    const measurement=fs.existsSync(path.join(locker,'measure.json'))?data(locker,'measure.json'):null;
    const field=data(locker,'dawn-field.json'),closed=data(locker,'dawn-closed.json');
    for(const key of ['source','seed','version','view','size','samples','natural','camera','lights','exposure']){
      assert.deepEqual(field[key],closed[key]);
    }
    assert.equal(field.view,'hatch');
    for(const r of [field,closed]) {
      const file=r===field?'dawn-field.png':'dawn-closed.png';
      assert.equal(r.files[file],digest(read(locker,file)));
    }
    assert(measurement||draft,'Finish the paired shutter and resolution checks');
    output.locker={record:brief(field),survey:measurement?.geometry,
      strip:measurement?.strip,meters:measurement?.strips,disks:measurement?.disks};
    await addPair('locker',compares.locker(root,measurement));
  }
  if(fs.existsSync(path.join(root,'tidal-1/day-focus-meter.json'))){
    const {tag,...pair}=compares.shallows(root);
    await addPair(tag,pair);
  }else if(!draft)throw Error('Missing shelf comparison');
  if(fs.existsSync(path.join(root,'tidal-2/day-focus-meter.json'))){
    const {tag,...pair}=compares.patterns(root);
    await addPair(tag,pair);
  }else if(!draft)throw Error('Missing repeated wave test');
  if(fs.existsSync(path.join(root,'tidal-3/dawn-focus-meter.json'))){
    const {tag,...pair}=compares.length(root);
    await addPair(tag,pair);
  }else if(!draft)throw Error('Missing short path test');
  if(fs.existsSync(path.join(root,'steps-1/traces.json'))){
    const {tag,...pair}=compares.routes(root);
    await addPair(tag,pair);
  }else if(!draft)throw Error('Missing exposure survey');
  for(const [file,readPair] of [['sunbed-1/direct.json',compares.direct],
     ['lightmap-1/glitter.json',compares.passage],['eyepiece-1/aperture.json',compares.sight],['lightmap-2/bent.json',compares.returned],
     ...['day','dawn','night'].map(t=>['coast-11/channel.json',root=>require('./channel.cjs').compare(root,t)]),['lenses-1/dawn-angle.json',compares.glare],
     ['compass-2/paired.json',lanterns.launch],['model-9/lamp.json',lanterns.petals],
     ['berth-2/lamp.json',lanterns.departure],
     ['model-10/cleat.json',root=>require('./pier.cjs').compare(root,'cleat')],
     ['watch-2/clock.json',root=>require('./pier.cjs').compare(root,'clock')],
     ...['day','dawn','night'].map(t=>['model-13/'+t+'-crossing.json',root=>require('./crossing.cjs').compare(root,t)]),
     ...['day','dawn','night','lamp'].map(t=>[(t==='lamp'?'model-13':'lobe-1')+'/'+t+'-eyes.json',root=>require('./watches.cjs').compare(root,t)]),
     ...[false,true].map(finite=>['manifold-8/report.json',root=>require('./manifold.cjs').compare(root,finite)]),
     ...['day','dawn','night'].map(t=>['../glass/lock9/metrics.json',root=>require('./crowns.cjs').compare(root,t)]),
     ['lens-10/night-scattered.json',compares.lens],
     ['lens-10/dawn-scattered.json',root=>compares.lens(root,'dawn')]]){
    if(fs.existsSync(path.join(root,file))){
      const {tag,...pair}=readPair(root);
      await addPair(tag,pair);
    }else if(!draft)throw Error('Missing measurements in '+file);
  }
  for(const {tag,...pair} of extra)await addPair(tag,pair);
  for(const {shots,tag,size,...item} of workshop()){
    assert(guide.stops[item.study]&&/^[a-z0-9-]+$/.test(tag));
    for(const [i,[href,hash]] of shots.entries()){
      const key=tag+'-'+i;
      await add(key,href,read(source,href));
      const {width,height,sha256}=output.plates[key];
      assert.deepEqual([width,height],size,href);
      assert.equal(sha256,hash,href);
    }
    output.pairs.push({tag,...item});
  }
  assert.equal(new Set(output.pairs.map(p=>p.tag)).size,output.pairs.length);
  const payload=read(light,'layers.js');
  assert.equal(digest(payload),bundle.sha256);
  const js='((review)=>{if(typeof module==="object"&&module.exports)module.exports=review;else globalThis.TideGate=review;})('+
    JSON.stringify(output,null,2)+');\n';
  assert(!/<\/script/i.test(js));
  // Complete all checks before updating any reading files.
  for(const [href,bytes] of photos)write(source,href,bytes);
  write(source,'layers.js',payload);
  write(source,'review.js',js);
  console.log(Object.keys(output.plates).length,'plates',photos.length,'new prints',
    bundle.bytes,'bytes of light passes',draft?'working copy':'reviewed');
  return output;
}

function verify(strict=true){
  const review=require('../review.js');
  const pages={};
  if(strict)assert(!review.draft,'A preview cannot be released as a measured edition');
  for(const [id,r] of Object.entries(review.studies)){
    if(strict)assert.equal(r.hash,digest(read(source,id+'/report.json')),id+' study changed');
  }
  for(const [key,p] of Object.entries(review.plates)){
    const bytes=read(source,p.href);
    assert.equal(p.sha256,digest(bytes),key);
    assert.equal(bytes.length,p.bytes);
    pages[key]='data:image/webp;base64,'+bytes.toString('base64');
  }
  if(strict){
    const cards=workshop();
    assert.deepEqual(cards.map(x=>x.tag),review.pairs.filter(p=>p.workshop).map(p=>p.tag));
    for(const {shots,size,...record} of cards){
      assert.deepEqual(record,review.pairs.find(p=>p.tag===record.tag),record.tag+' study changed');
    }
  }
  assert.equal(digest(read(source,'layers.js')),review.light.sha256);
  return pages;
}

function pack(destination,draft=false){
  const pages=verify(!draft);
  bind({source,edition:'GatePlates',pages,scripts,lazy:['layers.js'],styles,
    remove:[
      [/<a data-local [^>]+>[\s\S]*?<\/a>/g,''],
      [/<noscript>[\s\S]*?<\/noscript>/,'']
    ],
    header:()=>'<header class="away"><a href="#view=harbour">Materials Explorer</a> · A field study</header>',
    attribution:'The Tide Gate is an original Constellate study. The five concept illustrations were made with the built-in ImageGen tool. The models and light studies were rendered separately. Image terms are separate from the code. Research links open externally.',
    destination:path.join(destination,'The Tide Gate.html')});
}
module.exports={pack,verify,native,source,scripts,styles};

if(require.main===module){
  const [action,folder,stage,...rest]=process.argv.slice(2);
  const draft=process.argv.includes('--draft');
  if(action==='build'&&folder&&stage){
    const choices=rest.filter(x=>x!=='--draft');
    const extra=choices[0]?data(process.cwd(),choices[0]):[];
    native(folder,stage,draft,extra).catch(e=>{console.error(e);process.exitCode=1;});
  }else if(action==='pack'&&folder)pack(folder,draft);
  else if(action==='verify')console.log(Object.keys(verify(!draft)).length,'verified frames');
  else throw Error('Use build ROOT STAGE [PAIRS] [--draft], pack OUT [--draft], or verify');
}
