'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport}=require('@modelcontextprotocol/client/stdio');
const api=require('../operations.cjs');
const R=require('../../scenes/inventory/register.js');
const {model}=api.room;
const catalog=objects=>api.execute('catalog',{model,objects});
const ids=items=>items.map(r=>r.id);

test('inspection links describe a registered image at each distance and light',()=>{
  const {fileURLToPath}=require('node:url');
  const {createHash}=require('node:crypto');
  for(const id of ['star-glass','reading-lamp','atlas']){
    const {zoom}=catalog({id});
    if(!R.reviews.edition){assert.equal(zoom,undefined);continue;}
    assert.deepEqual(zoom.map(v=>v.factor),[1,2,6,18]);
    let bounds=zoom[0].rect;
    assert.deepEqual(bounds,[0,0,1664,936]);
    for(const {factor,width,height,rect,images,name,check} of zoom){
      assert(name&&check);
      const [x,y,w,h]=rect,[i,j,a,b]=bounds;
      assert(x>=i&&y>=j&&x+w<=i+a&&y+h<=j+b);
      assert.deepEqual([width,height],[w*factor,h*factor]);
      assert.deepEqual(images.map(r=>r.frame),['0615-off','0000-on']);
      for(const {frame,webpSHA256,url,image} of images){
        assert.equal(new URL(url).hash,'#item='+id+'&zoom='+factor+'&light='+frame);
        assert.equal(createHash('sha256').update(fs.readFileSync(fileURLToPath(image))).digest('hex'),webpSHA256);
      }
      bounds=rect;
    }
    zoom[0].rect[0]=10;
    assert.equal(catalog({id}).zoom[0].rect[0],0);
  }
});

test('the room register pages in stable order and keeps Mood independent',()=>{
  const room=api.execute('catalog',{model});
  assert.deepEqual(room.objects.groups,R.groups);
  assert.deepEqual(room.objects.count,R.count);
  assert.deepEqual(Object.keys(room.axes),['mood.time','mood.lamp']);
  assert.deepEqual(api.execute('describe',{model}).paths,Object.keys(room.axes));
  const all=[];
  let offset=0;
  do{
    const p=catalog({offset});
    assert.equal(p.total,R.rows.length);
    assert.equal(p.offset,all.length);
    assert.equal(p.count,Math.min(p.total-p.offset,room.objects.defaultLimit));
    assert(!p.items.some(r=>'parts' in r));
    all.push(...p.items);
    offset=p.nextOffset;
    assert.equal(offset,all.length===p.total?null:all.length);
  }while(offset!==null);
  assert.deepEqual(ids(all),ids(R.rows));
  assert.equal(catalog({offset:R.rows.length}).nextOffset,null);
});

test('filter on the verified score, status, role, group or original part',()=>{
  const selected=R.rows.filter(r=>r.importance>=4&&r.verified<=3&&r.verified<r.target);
  const review=catalog({minImportance:4,maxDetail:3,underTarget:true});
  assert.equal(review.total,selected.length);
  assert.deepEqual(ids(review.items),ids(selected.slice(0,review.count)));
  assert.equal(catalog({reviewed:true}).total,R.rows.filter(r=>r.status==='Accepted').length);
  assert.equal(catalog({reviewed:false}).total,R.rows.filter(r=>r.status!=='Accepted').length);
  const row=R.get('atlas');
  for(const q of [row.name,row.role.slice(0,36),row.parts[1]]){
    assert.deepEqual(ids(catalog({q:q.toUpperCase(),group:row.group,ids:['atlas']}).items),['atlas']);
  }
  assert.equal(catalog({part:'sheet.001'}).total,0);
  assert.deepEqual(ids(catalog({part:'Sheet.001'}).items),['atlas']);
  const order=['reading-lamp','star-glass','atlas'];
  assert.deepEqual(ids(catalog({ids:order}).items),ids(R.rows.filter(r=>order.includes(r.id))));
  for(const id of order){
    const detail=catalog({id}),row=R.get(id);
    for(const key of ['role','evidence','parts','verified','detail','reason','source'])
      assert.deepEqual(detail[key],row[key]);
    assert.equal(detail.studyPath??null,row.studyPath);
    assert.equal(new URL(detail.url).hash,'#item='+id);
  }
});

test('study IDs resolve to the Concepts library and keep visual feedback separate',()=>{
  const summary=catalog({ids:['star-glass','atlas','reading-lamp']});
  assert.equal(summary.count,3);
  for(const entry of summary.items){
    const r=catalog({id:entry.id});
    assert.deepEqual(entry.concepts,r.methods.map(m=>m.id));
    assert.equal(r.comparisons.filter(p=>p.id==='macro').length,R.reviews.edition?1:0);
    for(const pair of r.comparisons){
      assert(pair.note&&pair.left.label&&pair.right.label);
      assert.equal(pair.view,r.url+'&method='+encodeURIComponent(pair.id));
      assert(fs.existsSync(new URL(pair.view)));
      assert.notEqual(pair.left.url,pair.right.url);
      if(pair.id==='macro'){
        const view=r.url+'&zoom=18&light=0615-off';
        assert.deepEqual([pair.left.view,pair.right.view],[view+'&earlier=1',view]);
        assert.deepEqual([pair.left.samples,pair.right.samples],[28,28]);
        const room=require('../../scenes/edition/frames/index.json');
        const views=require('../../scenes/edition/inspection/frames/index.json');
        const tagged=Object.hasOwn(room,'device');
        const matched=tagged?require('../../scenes/inventory/proofs/matched-device.json'):require('../../scenes/inventory/proofs/matched.json');
        for(const record of [views,matched,pair]){
          assert.equal(Object.hasOwn(record,'device'),tagged);
          assert.deepEqual(record.device,room.device);
        }
        if(tagged){
          assert.deepEqual(Object.keys(pair.device).sort(),['backend','helperSHA256','launcherSHA256','name']);
          assert.notEqual(pair.device,matched.device);
        }
        const file=path.basename(new URL(pair.left.url).pathname);
        assert(file.endsWith(tagged?'-matched-device.webp':'-matched.webp'));
        const left=matched.images[file],zoom=r.zoom.find(v=>v.factor===18);
        const right=zoom.images.find(image=>image.frame==='0615-off');
        assert.deepEqual([left.subject,left.factor,left.rect,matched.frame],[r.id,18,zoom.rect,'0615-off']);
        assert.equal(pair.left.webpSHA256,left.webpSHA256);
        assert.deepEqual([pair.right.url,pair.right.webpSHA256],[right.image,right.webpSHA256]);
        for(const side of [pair.left,pair.right]){
          assert.match(side.label,/\b28 samples\b/);
          assert.equal(side.webpSHA256,require('node:crypto').createHash('sha256').update(fs.readFileSync(new URL(side.url))).digest('hex'));
        }
      }
      for(const side of [pair.left,pair.right]){
        const url=new URL(side.url);
        assert(url.protocol==='file:'&&fs.existsSync(url));
      }
    }
    assert(r.methods.every(m=>m.check.length));
    const guides=api.execute('catalog',{concepts:{ids:r.concepts}});
    assert.deepEqual(ids(guides.items),r.concepts);
    if(entry.id!=='reading-lamp'){
      assert.equal(entry.userVisual.score,3);
      assert.equal(entry.userVisual.outOf,10);
      assert.equal(entry.userVisual.approximate,true);
    }
    assert.deepEqual(entry.userVisual,r.userVisual);
    assert.deepEqual(entry.reviewVisual,r.reviewVisual);
    assert.equal(entry.verified,R.get(entry.id).verified);
    const child=R.rows.find(q=>q.study===entry.id&&!q.primary);
    assert(!('userVisual' in catalog({id:child.id})));
    assert.equal(child.userVisual,null);
  }
});

test('only primary object details link to trials, separately from the assessed image',t=>{
  const {pathToFileURL}=require('node:url');
  const {objects}=api.execute('catalog',{model});
  const read=fs.readFileSync;
  t.mock.method(fs,'readFileSync',(file,...args)=>{
    assert.doesNotMatch(String(file),/\.(md|html)$/i,'An object lookup read study documents');
    return read(file,...args);
  });
  const roots=['star-glass','reading-lamp'];
  assert(!objects.fields.includes('experiment'));
  assert(!catalog({ids:roots}).items.some(r=>'experiment' in r));
  for(const id of roots){
    const item=catalog({id}),s=R.study(id);
    const url=pathToFileURL(path.resolve(__dirname,'../../scenes/studies',s.path,s.experiment.path,'index.html')).href;
    assert.deepEqual(item.experiment,{title:s.experiment.title,url});
    assert(fs.statSync(new URL(url)).isFile());
    assert.deepEqual(item.reviewVisual,s.reviewVisual);
    assert.notEqual(new URL(item.reviewVisual.proof,item.url).href,url);
    for(const edition of ['atelier','observatory'])if(objects[edition])
      assert(!('experiment' in catalog({edition,id})));
  }
  for(const id of ['atlas','meridian','lamp-foot',R.rows.find(r=>!r.study).id])
    assert(!('experiment' in catalog({id})),id);
});

test('a reviewed room pairs every original frame and keeps exact names separate',()=>{
  const {objects}=api.execute('catalog',{model});
  const present=!!R.reviews.edition;
  assert.equal(!!objects.revised,present);
  assert.equal(objects.fields.includes('revisedPart'),present);
  const night=api.execute('new',{model,values:{'mood.time':'00:00'},locks:['mood.time']});
  const resolved=api.execute('resolve',{spec:night});
  assert.equal(!!resolved.revised,present);
  assert.equal(resolved.preview,'scenes/frames/0000-on.webp');
  if(!present){
    assert.throws(()=>catalog({revisedPart:'Sheet'}),e=>api.issue(e).path==='/objects/revisedPart');
    return;
  }
  const M=require('../../scenes/model.js');
  const names=new Set();
  for(const entry of R.rows){
    const r=catalog({id:entry.id});
    assert.deepEqual(r.parts,entry.parts);
    for(const name of r.revisedParts){
      assert(!names.has(name),name);
      names.add(name);
      assert.deepEqual(ids(catalog({revisedPart:name}).items),[entry.id]);
    }
  }
  assert.equal(objects.revised.parts,names.size);
  assert.equal(catalog({revisedPart:'unknown part name'}).count,0);
  for(const {time} of M.entries)for(const lamp of ['off','on','auto']){
    const spec={...M.create(time,lamp),locks:night.locks};
    const {frame,revised}=api.execute('resolve',{spec});
    assert.equal(revised.preview,'scenes/edition/frames/'+frame+'.webp');
    const view=new URLSearchParams(new URL(revised.url).hash.slice(1));
    assert.deepEqual([view.get('edition'),view.get('time'),view.get('lamp'),view.get('lock')],['studies',time,lamp,'time']);
    assert.equal(Object.keys(revised.relativeLuminancePercent).length,5);
  }
  const dark=api.execute('patch',{spec:night,changes:{'mood.lamp':'off'}});
  const [unlit,lit]=api.execute('diff',{a:dark,b:night}).frames;
  assert.deepEqual(lit.revised,resolved.revised);
  assert(unlit.revised.relativeLuminancePercent.Atlas<lit.revised.relativeLuminancePercent.Atlas);
});

if(R.reviews.edition)test('the five Mood readings sample the same subjects and the new lamp illuminates paper',t=>{
  const M=require('../../scenes/model.js');
  const bind=require('../../scenes/inventory/map.js');
  const maps=[bind(R,require('../../scenes/inventory/picking.js')),
    bind(R,require('../../scenes/inventory/revised.js'),require('../../scenes/inventory/assignments.json'))];
  const samples=[require('../../scenes/frames/samples.js'),require('../../scenes/edition/frames/samples.js')];
  assert.deepEqual(samples[0].patches,samples[1].patches);
  const subjects={Window:['sky-plane'],'Star glass':['star-glass'],Brass:['press-collector'],
    Walnut:['writing-table','desk-wear'],Atlas:['atlas']};
  for(const [i,map] of maps.entries()){
    const {width,height,patches,values}=samples[i];
    for(const {name,x,y,w,h} of patches){
      for(let v=y+.5;v<y+h;v+=2)for(let u=x+.5;u<x+w;u+=2){
        const n=map.pick(u/width,v/height);
        assert(n,'Unmapped sample in '+name);
        const row=map.owning(n.name);
        assert(subjects[name].includes(row.study||row.id),name+' sampled '+row.id);
      }
    }
    const atlas=patches.findIndex(p=>p.name==='Atlas'),window=patches.findIndex(p=>p.name==='Window');
    const gains=M.entries.map(({time})=>{
      const [off,on]=['off','on'].map(lamp=>values[M.resolve(M.create(time,lamp)).frame]);
      assert(Math.abs(on[window]-off[window])<.25,'Lamp changed the sky at '+time);
      assert(on[atlas]-off[atlas]>1,'Weak reading light at '+time);
      return on[atlas]-off[atlas];
    });
    const gain=time=>gains[M.entries.findIndex(m=>m.time===time)];
    assert(gain('00:00')>gain('06:15'));
    t.diagnostic((i?'Revised':'Original')+' atlas gain in luminance points at midnight '+gain('00:00').toFixed(2)+
      ', at first light '+gain('06:15').toFixed(2)+', smallest '+Math.min(...gains).toFixed(2));
  }
});

test('reject mixed catalogs and malformed filters with precise paths',()=>{
  for(const [objects,at] of [[null,''],[[],''],[{q:' '},'/q'],[{part:4},'/part'],[{group:'other'},'/group'],
    [{id:'atlas',limit:1},'/id'],[{ids:['atlas','atlas']},'/ids'],[{ids:['atlas','other']},'/ids/1'],
    [{underTarget:1},'/underTarget'],[{reviewed:'true'},'/reviewed'],[{offset:-1},'/offset'],
    [{minImportance:0},'/minImportance'],[{maxDetail:2.5},'/maxDetail'],[{limit:51},'/limit'],
    [{experiment:true},'/experiment'],[{'light/lamp':true},'/light~1lamp']]){
    assert.throws(()=>catalog(objects),e=>api.issue(e).path==='/objects'+at);
  }
  for(const extra of [{},{model:api.models[0]},{model:api.placementModel}]){
    assert.throws(()=>api.execute('catalog',{...extra,objects:{}}),e=>api.issue(e).path==='/objects');
  }
  assert.throws(()=>api.execute('catalog',{model,objects:{},library:{}}),e=>api.issue(e).code==='ARGUMENTS');
  assert.throws(()=>api.execute('new',{model,objects:{}}),e=>api.issue(e).path==='/objects');
});

test('a portable room works alone and only accepted evidence changes a score',t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'observatory-register-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const copy=name=>fs.copyFileSync(path.resolve(__dirname,'../../scenes',name),path.join(dir,name));
  for(const file of ['commands.cjs','model.js'])copy(file);
  const commands=require(path.join(dir,'commands.cjs'));
  assert.equal(commands.inventory,null);
  assert(!('objects' in commands.execute('catalog',{model})));
  assert.equal(commands.execute('new',{model}).mood.time,'06:15');
  fs.mkdirSync(path.join(dir,'inventory'));
  for(const file of ['register.js','query.cjs','objects.json'])copy('inventory/'+file);
  const revisedIdentity={name:'Endband cores',role:'Give the striped headbands their shape.'};
  const finding={score:4,assessment:'New construction.',revisedIdentity};
  const review={id:'atlas',status:'Accepted',score:5,path:'atlas',assessment:'Accepted test.',
    comparisons:[{id:'macro'}],findings:{'atlas-cords':finding}};
  const draft={id:'star-glass',status:'Review',findings:{vernier:finding}};
  fs.writeFileSync(path.join(dir,'inventory/reviews.json'),JSON.stringify({studies:[review,draft]}));
  const q=require(path.join(dir,'inventory/query.cjs'));
  const detail=q.query({id:'atlas'});
  assert.deepEqual(detail.comparisons,[]);
  assert.equal(detail.verified,5);
  assert.equal(detail.detail,R.get('atlas').detail);
  assert.equal(detail.studyPath,'studies/atlas/index.html');
  assert.equal(detail.reason,review.assessment);
  assert(!('draftDetail' in detail));
  const proposed=q.query({id:'vernier'});
  assert.equal(proposed.draftDetail,finding.score);
  assert.equal(proposed.verified,proposed.detail);
  assert.equal(proposed.reason,finding.assessment);
  assert.equal(proposed.status,'Review');
  assert.equal(q.query({ids:['vernier'],reviewed:false}).items[0].draftDetail,finding.score);
  assert.deepEqual(ids(q.query({reviewed:true}).items),['atlas','atlas-cords']);
  assert.equal(q.query({ids:['atlas'],maxDetail:4}).total,0);
  const register=require(path.join(dir,'inventory/register.js'));
  const id='atlas-cords',row=register.get(id),item=q.query({id});
  assert(!('revisedIdentity' in detail));
  assert(!('revisedIdentity' in q.query({id:'vernier'})));
  assert.deepEqual(item.revisedIdentity,revisedIdentity);
  for(const key of ['name','role','quantity','source','parts','evidence'])assert.deepEqual(item[key],R.get(id)[key]);
  item.revisedIdentity.name='Local edit';
  for(const term of [row.name,row.role,revisedIdentity.name,revisedIdentity.role]){
    const list=q.query({q:term.toUpperCase(),ids:[id,'vernier']});
    assert.deepEqual(ids(list.items),[id]);
    assert.deepEqual(list.items[0].revisedIdentity,revisedIdentity);
  }
  const original=register.exportRows([row]);
  assert(original.includes(row.name)&&!original.includes(revisedIdentity.name));
  for(const revised of [false,true]){
    const csv=register.exportParts([{name:'Cord'}],{revised,owning:()=>row});
    assert(csv.includes('"'+id+'","'+(revised?revisedIdentity.name:row.name)+'"'));
    assert(csv.includes('"'+row.source+'"'));
  }
});

test('CLI, local HTTP and MCP return the same room object register and errors',async t=>{
  const server=await require('../server.cjs').listen({port:0});
  const client=new Client({name:'room-object-tests',version:'1.0.0'});
  t.after(async()=>{
    await client.close();
    api.shutdown();
    await new Promise(resolve=>server.close(resolve));
  });
  await client.connect(new StdioClientTransport({command:process.execPath,args:[require.resolve('../mcp.mjs')]}));
  const {tools}=await client.listTools();
  const schema=tools.find(t=>t.name==='catalog').inputSchema.properties.objects;
  assert.deepEqual(Object.keys(schema.properties).sort(),[...api.execute('catalog',{model}).objects.fields].sort());
  assert(!tools.find(t=>t.name==='new').inputSchema.properties.objects);
  const extra=R.reviews.edition?[{revisedPart:catalog({id:'atlas'}).revisedParts[0]}]:[];
  const component='atlas-bookmark';
  const topics=catalog({id:component,guide:'index'});
  extra.push({id:component,guide:'recipe'},{id:component,guide:'index'});
  if(topics.available)extra.push({id:component,guide:'section',section:topics.sections[0].id});
  for(const objects of [{id:'atlas'},{id:'reading-lamp'},{q:'lamp',limit:2},{part:'Sheet.001'},...extra,{id:'missing'}]){
    const params={model,objects};
    const failed=objects.id==='missing';
    let expected;
    if(failed)assert.throws(()=>catalog(objects),e=>{
      expected=api.issue(e);
      return expected.path==='/objects/id'&&expected.code==='UNKNOWN_ID';
    });
    else expected=catalog(objects);
    const run=spawnSync(process.execPath,[require.resolve('../cli.cjs'),'catalog','-'],{
      input:JSON.stringify(params),windowsHide:true,encoding:'utf8',timeout:30000
    });
    assert.equal(run.status,failed?2:0,run.error?.message||run.stderr);
    assert.deepEqual(failed?JSON.parse(run.stderr).error:JSON.parse(run.stdout),expected);
    // The next spawnSync can block this server's event loop past its idle timeout.
    const http=await fetch('http://127.0.0.1:'+server.address().port+'/api/studio',{
      method:'POST',headers:{'Content-Type':'application/json',Connection:'close'},body:JSON.stringify({method:'catalog',params})
    });
    assert.equal(http.status,failed?400:200);
    assert.deepEqual(await http.json(),failed?{error:expected}:{result:expected});
    const reply=await client.callTool({name:'catalog',arguments:params});
    assert.equal(!!reply.isError,failed);
    assert.deepEqual(JSON.parse(reply.content[0].text),reply.structuredContent);
    assert.deepEqual(reply.structuredContent,failed?{error:expected}:expected);
  }
});
