'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const sha=text=>require('node:crypto').createHash('sha256').update(text).digest('hex');
const stamp=obj=>sha(JSON.stringify(obj));
const api=require('../operations.cjs');
const R=require('../../scenes/inventory/register.js');
const {model}=api.room;
const scenes=path.resolve(__dirname,'../../scenes');
const catalog=objects=>api.execute('catalog',{model,objects});

// A portable copy allows an in-progress publication without touching the actual
// studies. The deliberately incorrect path in reviews must never select a file.
function fixture(t,room){
  // Resolve the system temp alias just as the guide loader resolves its root on macOS.
  const dir=fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(),'room-guides-')));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const inventory=path.join(dir,'inventory'),atlas=path.join(dir,'studies','atlas');
  fs.mkdirSync(inventory);
  fs.mkdirSync(atlas,{recursive:true});
  for(const name of ['model.js','inventory/query.cjs','inventory/register.js','inventory/guides.cjs','inventory/objects.json'])
    fs.copyFileSync(path.join(scenes,name),path.join(dir,name));
  const studies=[{id:'atlas',path:'../../other',takeaway:'Keep the edge thin.'}];
  const reviews={studies};
  if(room){
    // Isolate guide selection from the separately tested frame and picker validations.
    reviews.studies=Object.keys(room.defaults).map(id=>({id,status:'Accepted',score:4,path:'../../other'}));
    reviews.edition={sourceSHA256:room.sourceSHA256,geometrySHA256:room.fixed.geometrySHA256};
    fs.mkdirSync(path.join(dir,'edition/frames'),{recursive:true});
    fs.mkdirSync(path.join(dir,'edition/inspection/frames'),{recursive:true});
    fs.writeFileSync(path.join(inventory,'edition.cjs'),'exports.create=()=>({});');
    fs.writeFileSync(path.join(dir,'edition/inspection/schema.cjs'),'exports.verify=index=>index;');
    fs.writeFileSync(path.join(dir,'edition/inspection/frames/index.json'),'{}');
    fs.writeFileSync(path.join(dir,'edition/frames/index.json'),JSON.stringify(room));
  }
  fs.writeFileSync(path.join(inventory,'reviews.json'),JSON.stringify(reviews));
  const reads=[],read=fs.readFileSync;
  t.mock.method(fs,'readFileSync',(file,...args)=>{
    if(typeof file==='string'&&/\.(md|webp|py)$/i.test(file))reads.push(path.basename(file));
    return read(file,...args);
  });
  const register=require(path.join(inventory,'query.cjs'));
  const fail=(code,path)=>{throw Object.assign(Error(code),{code,path});};
  const query=p=>register.query({id:'atlas-bookmark',...p},fail);
  return {register,query,reads,atlas,frames:room&&require(path.join(dir,'edition/frames/index.json'))};
}

const builders={'star-glass':'examples/vitreous/study.py','reading-lamp':'examples/fitting/study.py',atlas:'study.py'};
function reviewed(t){
  const sources={revisions:{}},defaults={};
  for(const [id,entry] of Object.entries(builders)){
    const files={'study.py':sha(id+'\n')};
    if(entry!=='study.py')files[entry]=sha(id+' assembly\n');
    sources.revisions[id]={files,sha256:stamp(files)};
    defaults[id]={angle:17.5,finish:id,enabled:true};
  }
  const f=fixture(t,{edition:'studies',sources,sourceSHA256:stamp(sources),defaults,fixed:{geometrySHA256:sha('fixture')}});
  const base=path.dirname(f.atlas);
  for(const [id,entry] of Object.entries(builders)){
    const folder=path.join(base,id.replaceAll('-','_'));
    fs.mkdirSync(path.dirname(path.join(folder,entry)),{recursive:true});
    fs.writeFileSync(path.join(folder,'AGENT-GUIDE.md'),'Recipe for '+id);
    fs.writeFileSync(path.join(folder,'INVESTIGATION.md'),'## Topic\nRecord.');
    fs.writeFileSync(path.join(folder,'study.py'),id+'\r\n');
    if(entry!=='study.py')fs.writeFileSync(path.join(folder,entry),id+' assembly\r\n');
  }
  return f;
}

test('only recipes identify the verified assembly selected for each reviewed study and its parts',t=>{
  const {query,reads,atlas,frames}=reviewed(t);
  for(const [id,entry] of Object.entries(builders)){
    const revision=frames.sources.revisions[id];
    const relative='studies/'+id.replaceAll('-','_')+'/'+entry;
    const root=query({id,guide:'recipe'}),child=R.rows.find(r=>r.study===id&&!r.primary);
    assert.deepEqual(root.assembly,{module:'scenes.'+relative.replace(/\.py$/,'').replaceAll('/','.'),path:relative,
      url:pathToFileURL(path.resolve(atlas,'../..',relative)).href,settings:frames.defaults[id],
      fileSHA256:revision.files[entry],revisionSHA256:revision.sha256,
      roomSourceSHA256:frames.sourceSHA256,roomGeometrySHA256:frames.fixed.geometrySHA256});
    assert.deepEqual(query({id:child.id,guide:'recipe'}).assembly,root.assembly);
    root.assembly.settings.angle=0;
    assert.equal(frames.defaults[id].angle,17.5);
    reads.length=0;
    assert(!('assembly' in query({id,guide:'index'})));
    assert(!('assembly' in query({id,guide:'section',section:'topic'})));
    assert.deepEqual(reads,['INVESTIGATION.md','INVESTIGATION.md']);
  }
  // An installed example is not evidence that an older room used it.
  const old=frames.sources.revisions['star-glass'];
  delete old.files[builders['star-glass']];
  old.sha256=stamp(old.files);
  frames.sourceSHA256=stamp(frames.sources);
  assert.equal(query({id:'star-glass',guide:'recipe'}).assembly.module,'scenes.studies.star_glass.study');
});

test('reject unverified settings, entry points and stale source hashes without substituting a study',t=>{
  const {query,frames,atlas}=reviewed(t),base=structuredClone(frames);
  const id='reading-lamp',entry=builders[id];
  const reject=()=>assert.throws(()=>query({id,guide:'recipe'}),/Unverified room assembly/);
  for(const change of [
    r=>{r.defaults[id]={bad:[]};}, r=>{delete r.defaults[id];},
    (r,f)=>{f[entry]=sha('stale');}, (r,f)=>{delete f['study.py'];},
    (r,f)=>{f['../study.py']=sha('redirect');}, (r,f)=>{f['examples/other/study.py']=sha('other');},
    (r,f)=>{delete f[entry];f['examples/fitting/metal.py']=sha('orphan');}
  ]){
    Object.assign(frames,structuredClone(base));
    const rev=frames.sources.revisions[id];
    change(frames,rev.files);
    rev.sha256=stamp(rev.files);
    frames.sourceSHA256=stamp(frames.sources);
    reject();
  }
  Object.assign(frames,structuredClone(base));
  frames.sourceSHA256=sha('wrong room');
  reject();
  frames.sources.revisions[id].sha256=sha('wrong revision');
  frames.sourceSHA256=stamp(frames.sources);
  reject();
  Object.assign(frames,structuredClone(base));
  fs.unlinkSync(path.join(atlas,'../reading_lamp',entry));
  reject();
});

test('a linked example cannot replace the selected builder, even with the same bytes',t=>{
  const {query,reads,atlas}=reviewed(t);
  const folder=path.join(atlas,'../star_glass/examples/vitreous');
  fs.renameSync(folder,folder+'-copy');
  fs.symlinkSync(folder+'-copy',folder,process.platform==='win32'?'junction':'dir');
  assert.throws(()=>query({id:'star-glass',guide:'recipe'}),/Unverified room assembly/);
  assert.deepEqual(reads,['AGENT-GUIDE.md']);
});

test('ordinary browsing, filtering and object details never read the study documents',t=>{
  const {register,query,reads,atlas}=fixture(t);
  fs.writeFileSync(path.join(atlas,'AGENT-GUIDE.md'),'Build from the hinge. Recipe-only marker.');
  fs.writeFileSync(path.join(atlas,'INVESTIGATION.md'),'## Paper\nSee [proof](plate.webp).');
  const {fields}=register.index();
  assert(fields.includes('guide')&&fields.includes('section'));
  const list=register.query({ids:['atlas','atlas-bookmark']}).items;
  assert.equal(list.find(x=>x.id==='atlas').takeaway,'Keep the edge thin.');
  assert(!('takeaway' in list.find(x=>x.id==='atlas-bookmark')));
  assert.equal(register.query({q:'recipe-only marker'}).total,0);
  for(const id of ['atlas','atlas-bookmark']){
    const item=query({id});
    assert.equal(item.takeaway,'Keep the edge thin.');
    assert(item.parts.length&&item.evidence);
    for(const key of ['guide','sections','text'])assert(!(key in item));
  }
  assert.deepEqual(reads,[]);
  const recipe=query({guide:'recipe'});
  assert(!('assembly' in recipe));
  assert.equal(recipe.text,'Build from the hinge. Recipe-only marker.');
  assert.equal(recipe.url,pathToFileURL(path.join(atlas,'AGENT-GUIDE.md')).href);
  assert.deepEqual(reads,['AGENT-GUIDE.md']);
  const index=query({guide:'index'});
  assert.deepEqual(index.sections,[{id:'paper',title:'Paper'}]);
  assert(!JSON.stringify(index).includes('plate.webp'));
  assert.deepEqual(reads,['AGENT-GUIDE.md','INVESTIGATION.md']);
});

test('a redirected study directory cannot substitute an unrelated document',t=>{
  const {query,reads,atlas}=fixture(t);
  const other=path.join(path.dirname(atlas),'other');
  fs.renameSync(atlas,other);
  fs.writeFileSync(path.join(other,'AGENT-GUIDE.md'),'Different study');
  fs.symlinkSync(other,atlas,process.platform==='win32'?'junction':'dir');
  assert.equal(query({guide:'recipe'}).available,false);
  assert.deepEqual(reads,[]);
});

test('an unpublished document can appear later and a section isolates one experiment',t=>{
  const {query,reads,atlas}=fixture(t);
  const investigation=path.join(atlas,'INVESTIGATION.md');
  for(const request of [{guide:'index'},{guide:'section',section:'edge'},{guide:'recipe'}]){
    const result=query(request);
    assert.equal(result.available,false);
    assert(!('text' in result||'sections' in result));
  }
  assert.deepEqual(reads,[]);
  fs.writeFileSync(investigation,'# Placeholder\n');
  assert.equal(query({guide:'index'}).available,false);
  const lines=['# Archive','Intro','## Édge ##','First trial','### Camera','[Plate](proof/detail.webp)',
    '~~~text','## Example','~~~','## Edge','Second trial','```js','## More code','```','## Result','Last trial'];
  fs.writeFileSync(investigation,'\ufeff'+lines.join('\r\n'));
  const index=query({guide:'index'});
  assert.deepEqual(index.sections,[{id:'edge',title:'Édge'},{id:'edge-2',title:'Edge'},{id:'result',title:'Result'}]);
  assert(!('text' in index));
  for(const [i,[start,end]] of [[2,9],[9,14],[14,16]].entries()){
    const {id,title}=index.sections[i];
    const item=query({guide:'section',section:id});
    assert.equal(item.section,id);
    assert.equal(item.title,title);
    assert.equal(item.text,lines.slice(start,end).join('\n'));
    assert(!('sections' in item||'parts' in item));
    assert.equal(new URL('proof/detail.webp',item.url).href,pathToFileURL(path.join(atlas,'proof/detail.webp')).href);
  }
  assert.throws(()=>query({guide:'section',section:'missing'}),{code:'UNKNOWN_ID',path:'/objects/section'});
  assert(reads.every(name=>name==='INVESTIGATION.md'));
});

test('guide inputs are limited to a study, a lookup kind and one exact index ID',t=>{
  const read=fs.readFileSync;
  t.mock.method(fs,'readFileSync',(file,...args)=>{
    assert(!/\.(md|webp)$/i.test(file),'invalid request read a document or asset');
    return read(file,...args);
  });
  const id='atlas',guide='recipe';
  for(const [p,code,key] of [
    [{guide},'MISSING_FIELD','id'],[{ids:[id],guide},'MISSING_FIELD','id'],
    [{id,section:'topic'},'MISSING_FIELD','guide'],[{id,guide:'section'},'MISSING_FIELD','section'],
    [{id:'../atlas',guide},'UNKNOWN_ID','id'],[{id:R.rows.find(r=>!r.study).id,guide},'INVALID_VALUE','id'],
    [{id,guide,limit:1},'ARGUMENTS','id'],[{id,guide:'index',section:'topic'},'ARGUMENTS','section'],
    [{id,guide,path:'other.md'},'UNKNOWN_FIELD','path'],[{id,guide:'../AGENT-GUIDE.md'},'INVALID_VALUE','guide'],
    [{id,guide:['index']},'INVALID_VALUE','guide'],
    ...['','../atlas','a/b','C:\\file','%2e%2e','a.md','x'.repeat(121),null,1,['x']].map(section=>
      [{id,guide:'section',section},'INVALID_VALUE','section'])
  ]){
    assert.throws(()=>catalog(p),e=>{
      assert.deepEqual([api.issue(e).code,api.issue(e).path],[code,'/objects/'+key]);
      return true;
    },JSON.stringify(p));
  }
});

test('published guides resolve from the root and every study-linked component',()=>{
  for(const study of R.reviews.studies){
    const rows=R.rows.filter(r=>r.study===study.id);
    assert(rows.length>1);
    for(const {id} of rows)assert.equal(catalog({id}).takeaway,study.takeaway);
    for(const guide of ['recipe','index']){
      const doc=guide==='recipe'?'AGENT-GUIDE.md':'INVESTIGATION.md';
      const root=catalog({id:study.id,guide});
      assert.equal(root.path,'studies/'+study.path+'/'+doc);
      assert.equal(root.url,pathToFileURL(path.join(scenes,root.path)).href);
      for(const row of rows)assert.deepEqual(catalog({id:row.id,guide}),{...root,id:row.id});
      if(!root.available)continue;
      if(guide==='recipe')assert(root.text.trim());
      else for(const {id,title} of root.sections){
        const one=catalog({id:rows.find(r=>!r.primary).id,guide:'section',section:id});
        assert.equal(one.title,title);
        assert.equal(one.study,study.id);
        assert(one.text.includes(title));
        assert(!('sections' in one));
      }
    }
  }
});

test('offline CLI and Node agree on a recipe, topic list and guarded errors',()=>{
  const id='atlas-bookmark';
  const section=catalog({id,guide:'index'}).sections?.[0].id;
  const cases=[{id,guide:'recipe'},{id,guide:'index'},{id,guide:'section',section:'../outside'}];
  if(section)cases.push({id,guide:'section',section});
  for(const objects of cases){
    const result=spawnSync(process.execPath,[require.resolve('../cli.cjs'),'catalog','-'],{
      input:JSON.stringify({model,objects}),windowsHide:true,encoding:'utf8',timeout:30000
    });
    const invalid=objects.section==='../outside';
    assert.equal(result.status,invalid?2:0,result.error?.message||result.stderr);
    if(invalid)assert.throws(()=>catalog(objects),e=>{
      assert.deepEqual(JSON.parse(result.stderr).error,api.issue(e));
      return true;
    });
    else assert.deepEqual(JSON.parse(result.stdout),catalog(objects));
  }
});
