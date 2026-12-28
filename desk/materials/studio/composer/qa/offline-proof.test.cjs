'use strict';
// Exercise the real offline build commands on synthetic files, never the study plates.
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const {createHash}=require('node:crypto');
const {spawnSync}=require('node:child_process');
const sharp=require('sharp');
const studio=path.resolve(__dirname,'../..');
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const png=(width,height,background)=>sharp({create:{width,height,channels:3,background}}).png().toBuffer();

function fixture(t,files){
  const scratch=path.join(studio,'.work');
  fs.mkdirSync(scratch,{recursive:true});
  const project=fs.mkdtempSync(path.join(scratch,'offline-proof-'));
  t.after(()=>{
    const actual=fs.realpathSync(project);
    assert.equal(path.dirname(actual),fs.realpathSync(scratch));
    assert.ok(path.basename(actual).startsWith('offline-proof-'));
    fs.rmSync(actual,{recursive:true,force:true,maxRetries:3});
  });
  const cwd=path.join(project,'desk/materials/studio'),file=name=>path.join(cwd,name);
  const read=name=>fs.readFileSync(file(name));
  function write(name,data){
    fs.mkdirSync(path.dirname(file(name)),{recursive:true});
    fs.writeFileSync(file(name),data);
  }
  for(const name of files)write(name,fs.readFileSync(path.join(studio,name)));
  write('../../../tools/browser.cjs','exports.dependency=require("node:module").createRequire('+
    JSON.stringify(require.resolve('../package.json'))+');');
  function run(...args){
    const r=spawnSync(process.execPath,args,{cwd,encoding:'utf8',timeout:60000,windowsHide:true,
      env:{...process.env,NOCTURNE_CACHE:path.join(project,'cache'),NOCTURNE_PYTHON:path.join(project,'no-python')}});
    if(r.error)throw r.error;
    return r;
  }
  return {file,read,write,json:name=>JSON.parse(read(name)),run};
}
function passes(result){assert.equal(result.status,0,result.stderr)}
function fails(result,pattern){assert.equal(result.status,1,result.stdout);assert.match(result.stderr,pattern)}

const scratch='.work/reflections/',out='reflections/views/',report='reflections/measurements.json';
const shots={case:[2000,1200,15],angle:[1570,942,12],handle:[1250,750,14],lift:[1250,750,14],balls:[760,258,15]};
const configs={name:'Room',map:'sky.hdr',spin:90};
const card={rgb:[.05,.05,.05],Y:.05,gain:1,rawY:.05};
const sky='synthetic sky';
function reflections(t){
  // Keep the command's local helpers together while supplying all images and readings here.
  const scripts=fs.readdirSync(path.join(studio,'reflections'))
    .filter(name=>name.endsWith('.cjs')&&!name.endsWith('.test.cjs'));
  const f=fixture(t,scripts.map(name=>'reflections/'+name));
  const views=Object.fromEntries(Object.entries(shots).map(([camera,[width,height,samples]])=>
    [camera,{width,height,samples,sha256:hash('old '+camera)}]));
  f.write('reflections/rigs/sky.hdr',sky);
  f.write(report,JSON.stringify({rooms:{control:{...configs,card,views,sourceHash:hash(sky)}}}));
  f.write('reflections/measurements.js','old mirror');
  f.write(out+'control-case.webp','old front');
  f.write(out+'control-module.webp','old desk');
  f.meter=record=>{
    f.write('reflections/rooms.json',JSON.stringify({control:record.config}));
    f.write(scratch+'grey.json',JSON.stringify({control:record}));
  };
  f.setFrame=async(camera,meter)=>{
    const [width,height,samples]=shots[camera],name=scratch+'control-'+camera+'.png';
    const bytes=await png(width,height,'#e6d296');
    f.write(name,bytes);
    const receipt={room:'control',camera,width,samples,meter,sha256:hash(bytes)};
    if(meter)f.write(name+'.json',JSON.stringify(receipt));
    return receipt;
  };
  f.pack=(...args)=>f.run('reflections/pack.cjs',...args);
  return f;
}

test('a backdated legacy render with matching inputs replaces both WebPs and supplies the readings',async t=>{
  const f=reflections(t);
  f.meter({...card,config:configs});
  for(const camera of Object.keys(shots))await f.setFrame(camera);
  const old=sharp(await png(2000,1200,'#473d28'));
  f.write(out+'control-case.webp',await old.clone().webp().toBuffer());
  f.write(out+'control-module.webp',await old.resize(1120).webp().toBuffer());
  fs.utimesSync(f.file(scratch+'control-case.png'),1e9,1e9);
  passes(f.pack());
  for(const [name,width] of [['case',2000],['module',1120]]){
    const image=sharp(f.read(out+'control-'+name+'.webp'));
    assert.equal((await image.metadata()).width,width);
    const [r,g,b]=await image.resize(1,1).raw().toBuffer();
    assert.ok(Math.abs(r-230)<4&&Math.abs(g-210)<4&&Math.abs(b-150)<4);
  }
  const manifest=f.json(report);
  assert.equal(manifest.rooms.control.views.case.sha256,hash(f.read(out+'control-case.webp')));
  assert.equal(String(f.read('reflections/measurements.js')),'window.testRooms='+JSON.stringify(manifest)+';\n');
  passes(f.run('reflections/readings.cjs'));
});

test('a changed room cannot reuse legacy angles or publish the new front before the checks finish',async t=>{
  const f=reflections(t),before=f.read(report);
  const meter={...card,config:{...configs,spin:70}};
  f.meter(meter);
  await f.setFrame('case',{...meter,sourceHash:hash(sky)});
  for(const camera of Object.keys(shots).slice(1))await f.setFrame(camera);
  fails(f.pack(),/control-angle/);
  assert.deepEqual(f.read(report),before);
  assert.equal(String(f.read('reflections/measurements.js')),'old mirror');
  assert.equal(String(f.read(out+'control-case.webp')),'old front');
  assert.equal(String(f.read(out+'control-module.webp')),'old desk');
});

test('new views bind PNG bytes, camera, samples, meter and sky to the pack and isolated preview',async t=>{
  const f=reflections(t),before=f.read(report);
  const meter={...card,config:configs,sourceHash:hash(sky)};
  f.meter(meter);
  const receipt=await f.setFrame('case',meter);
  const stamp=scratch+'control-case.png.json';
  for(const changed of [{sha256:hash('stale')},{camera:'angle'},{room:'other'},{samples:4},{width:1600},
    {meter:{...meter,gain:1.04}},{meter:{...meter,config:{...configs,spin:60}}}]){
    f.write(stamp,JSON.stringify({...receipt,...changed}));
    fails(f.pack('partial'),/control-case/);
  }
  f.write(stamp,JSON.stringify(receipt));
  f.write('reflections/rigs/sky.hdr','different sky');
  fails(f.pack('partial'),/control|sky/);
  f.write('reflections/rigs/sky.hdr',sky);
  passes(f.pack('partial'));
  assert.match(String(f.read(scratch+'preview.html')),/src="preview\.js"/);
  assert.ok(f.read(scratch+'preview.js').includes(hash(f.read(scratch+'views/control-case.webp'))));
  assert.equal(String(f.read(out+'control-case.webp')),'old front');
  assert.deepEqual(f.read(report),before);
  await f.setFrame('angle');
  fails(f.pack(),/control-angle/);
  for(const camera of Object.keys(shots).slice(1))await f.setFrame(camera,meter);
  passes(f.pack());
  assert.deepEqual(f.json(report).rooms.control.card,card);
  passes(f.run('reflections/readings.cjs'));
});

function catalogPage(f){
  const element=()=>({
    value:'',style:{},dataset:{},classList:{toggle(){}},setAttribute(){},
    getBoundingClientRect:()=>({top:0}),offsetHeight:20,clientHeight:100,
    replaceChildren(...nodes){this.children=nodes}
  });
  const nodes=new Map();
  const q=selector=>{
    if(!nodes.has(selector))nodes.set(selector,element());
    return nodes.get(selector);
  };
  const location={hash:''};
  const navigate=(_,title,hash)=>{location.hash=hash};
  const context=vm.createContext({window:{addEventListener(){}},location,URLSearchParams,
    history:{replaceState:navigate,pushState:navigate},matchMedia:()=>({matches:false}),
    document:{querySelector:q,querySelectorAll:()=>[],createElement:element}});
  vm.runInContext(String(f.read('catalog/inventory.js')),context);
  vm.runInContext(String(f.read('catalog/catalog.js')),context);
  q.location=location;
  return q;
}

test('indexing distinguishes new and changed files from reviewed maps without approving anything',async t=>{
  const f=fixture(t,['catalog/build.cjs','catalog/catalog.js','catalog/audit.cjs']);
  const row={kind:'Metal',technique:'Photograph',license:'CC0',source:'Study',url:'https://example.org/',note:'Test'};
  const entries=[{...row,title:'Tile',id:'tile',maps:{Colour:'colour.png',Roughness:'rough.png',New:'new.png'}},
    {...row,title:'Control',id:'photo',maps:{Colour:'photo.png'}}];
  const review={reason:'Study',status:'Reference'};
  f.write('catalog/entries.js','module.exports='+JSON.stringify(entries));
  f.write('catalog/reviews.js','module.exports='+JSON.stringify({tile:{...review,compare:'photo'},photo:{...review,compare:'tile'}}));
  const locked={};
  for(const [name,colour] of Object.entries({'colour.png':'red','rough.png':'orange','photo.png':'grey','new.png':'blue'})){
    const bytes=await png(16,16,colour);
    f.write('catalog/'+name,bytes);
    if(name!=='new.png')locked[name]=hash(bytes);
  }
  f.write('catalog/reviewed.json',JSON.stringify(locked));
  const updated=await png(16,16,'gold');
  f.write('catalog/rough.png',updated);
  const run=f.run('catalog/build.cjs','--index');
  passes(run);
  assert.match(run.stderr,/rough\.png/);
  assert.match(run.stderr,/new\.png/);
  assert.deepEqual(f.json('catalog/reviewed.json'),locked);
  const q=catalogPage(f),buttons=q('#channels').children;
  assert.doesNotMatch(q('#check').textContent,/pending|unreviewed/i);
  buttons[1].onclick();
  assert.equal(q.location.hash,'#item=tile&map=1');
  assert.equal(q('#digest').textContent,hash(updated));
  assert.match(q('#check').textContent,/pending|unreviewed/i);
  assert.doesNotMatch(q('#check').textContent,/SHA-256 at review/i);
  buttons[2].onclick();
  assert.equal(q.location.hash,'#item=tile&map=2');
  assert.match(q('#check').textContent,/pending|unreviewed/i);
  fails(f.run('catalog/audit.cjs'),/Visual recheck needed for rough\.png/);
  locked['rough.png']=hash(updated);
  locked['new.png']=hash(f.read('catalog/new.png'));
  f.write('catalog/reviewed.json',JSON.stringify(locked));
  passes(f.run('catalog/build.cjs','--index'));
  passes(f.run('catalog/audit.cjs'));
  const reviewed=catalogPage(f);
  reviewed('#channels').children[1].onclick();
  assert.doesNotMatch(reviewed('#check').textContent,/pending|unreviewed/i);
});
