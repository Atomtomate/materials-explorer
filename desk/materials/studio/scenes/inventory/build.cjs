'use strict';
// A single edit to the source records produces the same data in the offline
// viewer, Markdown index, spreadsheet extracts and agent commands.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const rows=require('./objects.json');
const R=require('./register.js');
const P=require('./picking.js');
const bind=require('./map.js');
const assignments=require('./assignments.json');
const library=require('../../concepts/library.js');
const methods=Object.fromEntries([...new Set(R.reviews.studies.flatMap(s=>s.methods.map(m=>m.id)))]
  .map(id=>[id,library.byId.get(id)?.title]));
const original=bind(R,P);
const reviews=R.reviews;
const reviewed=reviews.edition?bind(R,require('./revised.js'),assignments):null;
const inspections=reviewed?require('../edition/inspection/schema.cjs'):null;
const views=reviewed?require('../edition/inspection/frames/index.json'):null;
const deskViews=[
  ['0615-off','First light'],['0000-off','Midnight, lamp off'],['0000-on','Midnight, lamp on']
].map(([frame,label])=>({frame,label,src:'../edition/frames/'+frame+'.webp'}));
const {count}=R;
const prints=[
  {edition:'observatory',title:'Observatory',folder:'observatory'},
  {edition:'atelier',title:'Atelier',folder:'staged'}
].filter(p=>fs.existsSync(path.join(__dirname,p.folder,'manifest.json')))
  .map(p=>({...p,meta:require('./'+p.folder+'/manifest.json')}));
const trial=path.resolve(__dirname,'../trial');
const read=f=>fs.readFileSync(f,'utf8').replace(/\r\n/g,'\n');
const ids=new Set();
const positive=n=>Number.isInteger(n)&&n>=1&&n<=5;

function verifyMacro(study,pair){
  const {id}=study,frame='0615-off',factor=18;
  // The inspection schema already checks the room against these views.
  const tagged=views.device!==undefined;
  const matched=tagged?require('./proofs/matched-device.json'):require('./proofs/matched.json');
  if(tagged||matched.device!==undefined)require('../edition/device.cjs').same(matched.device,views.device);
  const early=require('./proofs/early.json');
  const source=/^proofs\/([a-z0-9-]+)-matched(-device)?\.webp$/.exec(pair.left.src);
  assert(source&&Boolean(source[2])===tagged,'Wrong 18× proof set for '+id);
  const checkpoint='proofs/'+source[1]+'-early.webp';
  assert(study.history.some(e=>e.proof===checkpoint),'Missing earlier inspection for '+id);
  assert.equal(pair.right.src,inspections.url(id,frame,factor));
  assert.deepEqual([matched.frame,matched.settings.samples,views.settings.samples],[frame,28,28]);
  assert.deepEqual({...matched.settings,threads:views.settings.threads},views.settings,'Different render settings for '+id);
  for(const key of ['sourceSHA256','geometrySHA256','targetsSHA256','workerSHA256'])
    assert.equal(matched[key],early[key],'Different checkpoint '+key);
  const image=matched.images[path.basename(pair.left.src)];
  const {rect}=inspections.targets.views[id].find(v=>v.factor===factor);
  assert(image,'Missing matched inspection for '+id);
  assert.deepEqual([image.subject,image.rect,image.factor,image.width,image.height],
    [id,rect,factor,rect[2]*factor,rect[3]*factor]);
  assert.equal(image.webpSHA256,inspections.hash(fs.readFileSync(path.join(__dirname,pair.left.src))));
  for(const side of [pair.left,pair.right])assert.match(side.label,/\b28 samples\b/);
}

function verify(){
  const verifiedViews=new Map();
  for(const {edition,title,folder,meta} of prints){
    const data=require('./'+folder+'/room.js');
    assert.equal(meta.version,'nocturne.'+edition+'-inventory@1');
    assert.equal(data?.version,meta.version);
    assert.equal(meta.identity.scene,reviews.scene);
    assert.deepEqual(meta.identity,data.identity,'Different '+title+' surface map');
    assert.equal(meta.identity.geometrySHA256,data.geometrySHA256);
    assert.equal(meta.families,data.rows.length);
    assert.equal(meta.objects,data.items.length);
    const file=path.join(__dirname,'..',edition,'index.json');
    if(fs.existsSync(file)){
      const index=require(file);
      const {scene,inputs,stageSHA256,fixed:{geometrySHA256,pieces}}=index;
      assert.deepEqual(meta.identity,{scene,inputs,stageSHA256,geometrySHA256,pieces},'Different '+title+' model');
      const hash=require('node:crypto').createHash('sha256').update(JSON.stringify(index)).digest('hex');
      assert.equal(meta.indexSHA256,hash,'Different '+title+' print set');
    }
    for(const name of ['objects.csv','parts.csv','TABLE.md'])
      assert(fs.statSync(path.join(__dirname,folder,name)).isFile());
  }
  assert.equal(P.geometrySHA256,reviews.originalGeometrySHA256,'Map is for a different room');
  assert.equal(reviews.scene,require('../model.js').room.id);
  assert.equal(count.parts,P.items.length);
  assert.equal(count.rows,rows.length);
  assert.equal(P.items.length,1863);
  assert.equal(count.effects,13);
  if(reviewed){
    const index=require('../edition/frames/index.json');
    assert.equal(count.accepted,reviews.studies.length,'Awaiting design review');
    assert.equal(reviewed.geometrySHA256,index.fixed.geometrySHA256,'Map is for a different revision');
    assert.equal(reviewed.geometrySHA256,reviews.edition.geometrySHA256,'Room review is stale');
    assert.equal(index.sourceSHA256,reviews.edition.sourceSHA256,'Sources changed after review');
    assert.equal(Object.keys(index.frames).length,36);
    const zoom=inspections.verify(views,index);
    for(const {frame,src} of deskViews){
      const bytes=fs.readFileSync(path.join(__dirname,src));
      assert.equal(inspections.hash(bytes),index.frames[frame].webpSHA256,'Different room frame '+frame);
    }
    for(const [id,anchor] of Object.entries(zoom.scale))
      assert.equal(reviewed.node(anchor.surface)?.study,id,'Scale references another surface');
    for(const task of inspections.jobs()){
      const stem=inspections.file(task),proof=inspections.url(task.subject,task.frame,task.factor);
      const bytes=fs.readFileSync(path.join(__dirname,proof));
      assert.equal(inspections.hash(bytes),zoom.images[stem].webpSHA256,'Different inspection '+stem);
      verifiedViews.set(proof,task.subject);
    }
    for(const node of reviewed.items){
      assert(reviewed.owning(node.name),'Missing reviewed part '+node.name);
      if(node.sample)assert.equal(reviewed.pick(...node.sample)?.name,node.name);
    }
  }
  const items=new Map(P.items.map(m=>[m.name,m]));
  for(const row of R.rows){
    assert.match(row.id,/^[a-z0-9]+(-[a-z0-9]+)*$/);
    assert(!ids.has(row.id),'Duplicate ID '+row.id);
    ids.add(row.id);
    for(const k of ['name','group','role','evidence','quantity'])assert(row[k]?.trim(),row.id+' '+k);
    for(const k of ['importance','detail','verified','target'])assert(positive(row[k]),row.id+' '+k);
    assert(row.target>=row.detail,row.id);
    if(reviewed&&row.study&&row.parts.length&&!reviewed.parts(row).length)
      assert(reviewed.shared(row)?.parts.length,'No revised surface for '+row.id);
    for(const name of row.parts){
      const o=items.get(name);
      assert(o,'Unrecognized or repeated part '+name);
      assert.equal(o.group,row.group,name+' collection');
      if(o.sample)assert.equal(P.pick(...o.sample),name);
      items.delete(name);
    }
    const [file,fn]=row.source.split('#');
    assert.match(file,/^[a-z_]+\.py$/);
    assert.match(fn,/^[a-z_]+$/);
    assert.match(read(path.join(trial,file)),new RegExp('^def '+fn+'\\(','m'));
  }
  assert.equal(items.size,0,'Missing native parts');
  assert.equal(reviews.studies.length,3);
  assert.equal(new Set(reviews.studies.map(s=>s.id)).size,3);
  for(const s of reviews.studies){
    assert.equal(R.get(s.id).primary,true);
    assert(s.criterion&&s.assessment&&s.history.length);
    assert(typeof s.takeaway==='string'&&s.takeaway.trim()&&s.takeaway.length<=200,s.id+' needs a short practical check');
    // A status change alone cannot promote a rating of an earlier image.
    const archived=[...s.history];
    if(s.status==='Accepted'&&s.reviewVisual!=null)
      assert.equal(verifiedViews.get(s.reviewVisual.proof),s.id,'Expected a verified inspection of '+s.id);
    else archived.push(s.reviewVisual);
    for(const entry of archived.filter(x=>x?.proof)){
      assert.match(entry.proof,/^proofs\/[a-z\d-]+\.(?:png|webp)$/);
      assert(fs.statSync(path.join(__dirname,entry.proof)).isFile());
    }
    for(const visual of [s.userVisual,s.reviewVisual].filter(Boolean)){
      assert(Number.isInteger(visual.score)&&visual.score>=1&&visual.score<=10&&visual.outOf===10);
      assert.match(visual.date,/^\d{4}-\d{2}-\d{2}$/);
    }
    assert(s.methods.length>0&&new Set(s.methods.map(m=>m.id)).size===s.methods.length);
    for(const m of s.methods)assert(methods[m.id]&&m.check?.trim(),s.id+' invalid method '+m.id);
    if(s.experiment!==undefined){
      assert.match(s.path,/^[a-zA-Z0-9][a-zA-Z0-9_-]*$/);
      assert.match(s.experiment?.path,/^examples\/[a-zA-Z0-9][a-zA-Z0-9_-]*$/,s.id+' expected one experiment folder under examples');
      const {title}=s.experiment;
      assert(typeof title==='string'&&title.trim()&&!/[\r\n\[\]]/.test(title),s.id+' invalid experiment title');
      for(const file of ['index.html','AGENT-GUIDE.md','INVESTIGATION.md']){
        const source=path.join(__dirname,'../studies',s.path,s.experiment.path,file);
        assert(fs.statSync(source,{throwIfNoEntry:false})?.isFile(),s.id+' missing experiment file '+file);
      }
    }
    if(s.comparisons){
      assert(Array.isArray(s.comparisons)&&s.comparisons.length>=2);
      const keys=s.comparisons.map(pair=>pair.id);
      assert(keys.includes('mesh')&&keys.includes('finish')&&keys.length===new Set(keys).size);
      const titles=new Set();
      for(const pair of s.comparisons){
        assert.match(pair.id,/^[a-z0-9]+(-[a-z0-9]+)*$/);
        assert.notEqual(pair.id,'room','Room is reserved for the combined comparison');
        const title=typeof pair.title==='string'&&pair.title.trim().toLowerCase();
        assert(title&&!titles.has(title),s.id+' needs a distinct comparison title for '+pair.id);
        titles.add(title);
        assert(pair.note&&pair.left.src!==pair.right.src);
        if(pair.id==='macro'){
          if(reviewed)verifyMacro(s,pair);
          continue;
        }
        for(const view of [pair.left,pair.right]){
          assert(view.label&&view.src.startsWith('../studies/'+s.path+'/'));
          assert.match(view.src,/^\.\.\/studies\/(?:[A-Za-z0-9_-]+\/)+[A-Za-z0-9_-]+\.(?:png|webp)$/);
          assert(fs.statSync(path.join(__dirname,view.src)).isFile());
        }
      }
    }
    assert.match(s.status,/^(Investigating|Review|Revise|Accepted)$/);
    for(const [id,finding] of Object.entries(s.findings||{})){
      const row=R.get(id);
      assert(row?.study===s.id&&!row.primary&&positive(finding.score)&&finding.assessment?.trim(),
        'Expected an individual finding for '+id);
      if(finding.revisedIdentity){
        const {name,role}=finding.revisedIdentity;
        assert(name?.trim()&&role?.trim()&&!/[\r\n|]/.test(name+role),'Invalid revision label for '+id);
        if(s.status==='Accepted')assert.deepEqual(row.revisedIdentity,{name,role},'Missing revision label for '+id);
      }
    }
    if(s.status==='Accepted'){
      assert(positive(s.score)&&s.score>=4);
      assert(s.history.some(entry=>entry.event==='Accepted'));
      assert(s.history.at(-1).event==='Accepted');
      for(const file of ['index.html','study.py','README.md','AGENT-GUIDE.md','INVESTIGATION.md'])
        assert(fs.existsSync(path.resolve(__dirname,'../studies',s.path,file)),s.id+' missing '+file);
    }else{
      assert.equal(R.get(s.id).verified,R.get(s.id).detail);
      assert.equal(R.get(s.id).studyPath,null);
    }
  }
}

function markdown(){
  const trialLink=s=>'['+s.experiment.title.replaceAll('|','\\|')+'](../studies/'+s.path+'/'+s.experiment.path+'/index.html)';
  const link=r=>{
    const url='index.html#item='+r.id,revision=r.revisedIdentity;
    if(!revision||revision.name===r.name)return '['+r.name+']('+url+')';
    return '['+r.name+']('+url+'&edition=original) → ['+revision.name+']('+url+'&edition=studies)';
  };
  const lines=[
    '# The Star Glass · Scene inventory',
    '',
    '[Inspect the room](index.html) · [Change the light](../index.html) · [Object table](objects.csv) · [Every Blender object](parts.csv) · [Review plan](../../workstreams/OBSERVATORY.md)',
    '',
    'There are **'+count.rows+' entries** in '+count.groups+' groups. The original room contains '+count.parts.toLocaleString('en-US')+' named Blender objects. Each appears once in the parts table. '+count.effects+' entries describe effects or details drawn within a shared surface, such as the rings of the planet. Quantities describe visible design units or repeated details, so they cannot be summed as mesh counts.',
    '',
    '## First pass on the rest of the room',
    '',
    '[Before and after](../studies/room_pass/index.html) · [150 assessments](../studies/room_pass/objects.csv) · [Study record](../studies/room_pass/README.md) · [Three selected designs](../../workstreams/OBSERVATORY.md#refinement-checkpoint--28-december-2026)',
    '',
    'The single pass covers 130 reworked entries and 20 fixed controls. Its provisional scores are separate from the verified inventory below.',
    '',
    '## Three investigations',
    '',
    ...(reviewed?['**Approved room** · '+deskViews.map(v=>'['+v.label+']('+v.src+')').join(' · '),'']:[]),
    '**Earlier desk views (Edition S)** · [First light](proofs/desk-dawn.webp) · [Midnight, lamp off](proofs/desk-dark.webp) · [Midnight, lamp on](proofs/desk-light.webp) · [Review notes and next objects](../../workstreams/OBSERVATORY.md#room-review--28-december-2026)',
    '',
    '[Building by object type](../studies/README.md) · [Geometry, materials and image quality](../edition/REALISM.md) · [Design methods](../../concepts/index.html)',
    '',
    ...(reviews.studies.some(s=>s.experiment)?[
      'A linked **visual rating** opens the image the reviewer scored. The trial links in **Decision** show experiments that may include later changes.',''
    ]:[]),
    '| Object | Importance /5 | Verified detail /5 | Draft detail /5 | Target detail /5 | Earlier user rating /10 | Independent visual rating /10 | Review | Decision |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |'
  ];
  if(prints.length)lines.splice(6,0,
    '## Painted rooms','',
    'From Mood, choose **Objects** to inspect the current painting. Each painting has its own camera, parts and provisional scores. The three investigations below use the original room camera.','',
    '| Room | Entries | Named objects | Downloads |',
    '| --- | ---: | ---: | --- |',
    ...prints.map(({title,edition,folder,meta})=>'| ['+title+'](index.html#item=star-glass&edition='+edition+') | ['+
      meta.families+']('+folder+'/TABLE.md) | '+meta.objects.toLocaleString('en-US')+' | ['+title+' items]('+folder+
      '/objects.csv) · ['+title+' parts]('+folder+'/parts.csv) |'),'');
  if(reviewed)lines.splice(6,0,
    '[Compare both designs](index.html#item=star-glass&edition=split) · [Every revised part](revised-parts.csv) · [Fit and scale measurements](../edition/qa/MEASUREMENTS.md) · [Render the studies together](../edition/RENDERER.md)','',
    'The revised build contains '+reviewed.items.length.toLocaleString('en-US')+' named objects. The new assemblies use stable component and part IDs. Printed marks on a leaf, the cut edges of a gathering and the rolled beads on the shade and socket can share a surface with their supporting parts. The individual parts downloads keep the original and revised builds separate.','',
    'Inspect the same room at 1×, 2×, 6× and 18× under first light or the midnight lamp. Start at the [globe scale](index.html#item=star-glass&zoom=6&light=0615-off), [shade rim](index.html#item=reading-lamp&zoom=6&light=0000-on) or [page tips](index.html#item=atlas&zoom=6&light=0615-off). Each closer view was rendered again with the same eye position, lens and light.','');
  for(const s of reviews.studies){
    const r=R.get(s.id);
    const status=r.studyPath?'[Accepted](../'+r.studyPath+')':r.status;
    const show=v=>v?(v.approximate?'≈':'')+v.score:'—';
    const visual=s.reviewVisual?.proof?'['+show(s.reviewVisual)+(r.status==='Accepted'?' · accepted':' · draft')+']('+s.reviewVisual.proof+')':show(s.reviewVisual);
    const decision=s.experiment?trialLink(s)+' · '+r.reason:r.reason;
    lines.push('| '+[link(r),r.importance,r.verified,r.draftDetail??'—',r.target,show(s.userVisual),visual,status,decision].join(' | ')+' |');
  }
  const pending=R.rows.filter(r=>r.status==='Revise');
  if(pending.length)lines.push('','[Needs revision · '+pending.length+' entries](index.html#item='+pending[0].id+'&edition=original&filter=revise). This filter follows the reviewer’s decision. A review can call for changes even when construction meets its target. The **Below detail target** filter compares verified detail with the target. Draft changes count only after approval.');
  lines.push('','The /5 columns track importance and construction. Visual quality is a separate judgement on a ten-point scale. The approximate user scores record feedback from 27 December 2026. They apply to the objects as discussed, with no specific render identified. A dash means no rating. An independent review of a later render leaves that feedback intact.','',
    'Original scores appear in the full table below. A change to verified detail requires a measured and visually reviewed result. Study links open the parent demonstrations. '+
      (reviewed?'Choose [Revised](index.html#item=star-glass&edition=studies) to inspect the approved objects together. ':'')+
      'Original part names and quantities refer to the unchanged reference room.','',
    '## Browse the room','',
    'Select a group to open its rows in the inspector or [jump to the full table](#all-entries). The last two columns count rows whose verified detail is below target. The last column narrows that list to items with importance 4 or 5.','',
    '| Group | Items | Original Blender objects | Below target | High importance and below target |',
    '| --- | ---: | ---: | ---: | ---: |');
  for(const group of [...R.groups,null]){
    const entries=group===null?R.rows:R.rows.filter(r=>r.group===group);
    const pending=entries.filter(r=>r.verified<r.target);
    const first=pending.find(r=>r.importance>=4)||pending[0]||entries[0];
    const url='index.html#item='+first.id+'&section='+encodeURIComponent(group);
    const label=group===null?'**Total**':'['+group+']('+url+')';
    const total=entries.reduce((a,r)=>a+r.parts.length,0);
    lines.push('| '+[label,entries.length,total.toLocaleString('en-US'),pending.length,pending.filter(r=>r.importance>=4).length].join(' | ')+' |');
  }
  lines.push('','## Reading the scores','',
    '| Rating | Importance in the room | Level of detail |',
    '| ---: | --- | --- |');
  const meanings=['Carries the outline or suggests a distant feature.','Has a recognizable profile and material.','Has distinct parts, surfaces and designed relationships.','Holds up close. Joints, finish, optics, lettering or lighting have deliberate structure.','Has independently verified controls, fit or operation, comparative renders and a repeatable study.'];
  for(let i=0;i<5;i++)lines.push('| '+[i+1,reviews.importance[i],reviews.levels[i]+'. '+meanings[i]].join(' | ')+' |');
  lines.push('','Importance is a design judgement about the composition and function. It is independent of mesh count and screen coverage. The target is the level useful in this room. Low-priority background features can be complete at a lower score.','',
    'For the independent visual review, a **3–4** reads as the right object with obvious shortcuts. A **5–6** works in one view but loses legibility or believable construction in another. A **7–8** holds together under changing light at desk size and close up, with specific limitations. A **9–10** also stands alongside the finest clock studies in its finish and visual character. These are judgement calls. The user scores are reported as given.','',
    '## Review history','');
  if(reviewed&&reviews.studies.some(s=>s.comparisons?.some(p=>p.id==='macro'))){
    const device=views.device?' The [render record](proofs/matched-device.json) identifies the same device for both images and the room.':'';
    lines.push('The **18× tab** compares two room designs at 06:15 with the lamp off and 28 samples per pixel on each side.'+device+' Other tabs use the settings of their individual studies. The [12-sample archive](proofs/early.json) preserves the first inspection.','');
  }
  for(const s of reviews.studies){
    lines.push('### '+s.name,'',s.takeaway,'',s.criterion,'');
    if(s.status==='Accepted')lines.push('[Agent guide](../studies/'+s.path+'/AGENT-GUIDE.md) · [Investigation and intermediate results](../studies/'+s.path+'/INVESTIGATION.md)','');
    if(s.experiment)lines.push('Open '+trialLink(s)+' for the comparison, build guide and investigation.','');
    if(s.comparisons){
      lines.push('| Comparison | A | B | Inspect |','| --- | --- | --- | --- |');
      const view=side=>'['+side.label+']('+side.src+')';
      for(const p of s.comparisons)
        lines.push('| '+['['+p.title+'](index.html#item='+s.id+'&method='+p.id+')',view(p.left),view(p.right),p.note].join(' | ')+' |');
      lines.push('');
    }
    for(const h of s.history)lines.push('- **'+h.date+' · '+h.event+'.** '+h.note+(h.proof?' [Inspect this iteration]('+h.proof+')':''));
    lines.push('','| Method | Visual check |','| --- | --- |');
    for(const m of s.methods)lines.push('| ['+methods[m.id]+'](../../concepts/index.html#concept='+m.id+') | '+m.check+' |');
    lines.push('');
  }
  lines.push('## All entries','');
  if(reviewed)lines.push('An arrow links an original item to its revised name. Quantities describe the original build. The [revised parts table](revised-parts.csv) lists every named object in the new assembly.','');
  for(const group of R.groups){
    const entries=R.rows.filter(r=>r.group===group);
    const total=entries.reduce((a,r)=>a+r.parts.length,0);
    lines.push('### '+group,'',entries.length+' entries · '+total+' original Blender objects','',
      '| Item | Original quantity | Importance | Original | Verified | Target | Role and evidence |',
      '| --- | --- | ---: | ---: | ---: | ---: | --- |');
    for(const r of entries){
      const after=r.status==='Accepted'?['**Revised**',r.revisedIdentity?.role,r.reason].filter(Boolean):
        r.draftDetail?['**'+r.status+' · draft detail '+r.draftDetail+'/5**',r.reason]:[];
      const notes=[r.role,r.evidence,...after].join(' ').trim().replaceAll('|','\\|');
      lines.push('| '+[link(r),r.quantity,r.importance,r.detail,r.verified,r.target,notes].join(' | ')+' |');
    }
    lines.push('');
  }
  lines.push('## Reproduce the inventory','',
    'From the Studio directory, run the following after [renderer setup](../../composer/RENDERER.md). '+
      (reviewed?'The first two commands use Python to check the original and revised picking maps.':'The first step reconstructs the original camera and geometry.')+
      ' The remaining steps use Node alone.','',
    '~~~powershell',
    '.\\run.ps1 -m scenes.inventory.picking --check',
    ...(reviewed?['.\\run.ps1 -m scenes.inventory.picking --edition --check','node scenes/edition/bake.cjs check',
      'node scenes/edition/inspection/bake.cjs check','node scenes/edition/qa/matched.cjs check','node scenes/edition/qa/lights.cjs']:[]),
    ...prints.map(p=>'node scenes/inventory/'+p.folder+'/build.cjs check'),
    'node scenes/inventory/build.cjs --check',
    '~~~','',
    'The [original records](objects.json) name the source function and exact Blender objects. Add a dated result to the [reviews](reviews.json) and run '+String.fromCharCode(96)+'node scenes/inventory/build.cjs'+String.fromCharCode(96)+' to refresh the offline viewer and tables. Each part inherits the importance and design score of its row. The [picking map](picking.py) samples the first visible surface at '+P.width+' × '+P.height+'. A hidden, very small, transparent or off-camera part can still be found by name.','');
  return lines.join('\n');
}

function outputs(){
  return {
    'data.js':'// Generated by scenes/inventory/build.cjs for offline use.\n'+
      'globalThis.StarGlassData='+JSON.stringify({rows,reviews,assignments,methods,
        zoom:inspections?{...inspections.targets,scale:views.scale}:undefined}).replaceAll('<','\\u003c')+';\n',
    'README.md':markdown(),
    'objects.csv':'\ufeff'+R.exportRows(R.rows),
    'parts.csv':'\ufeff'+R.exportParts(P.items,original),
    ...(reviewed?{'revised-parts.csv':'\ufeff'+R.exportParts(reviewed.items,reviewed)}:{})
  };
}
function build(check){
  ids.clear();
  verify();
  for(const [name,body] of Object.entries(outputs())){
    const location=path.join(__dirname,name);
    if(check)assert(read(location)===body.replace(/\r\n/g,'\n'),'Stale '+name+'. Run node scenes/inventory/build.cjs');
    else fs.writeFileSync(location,body);
  }
  return count;
}
if(require.main===module){
  assert(process.argv.slice(2).every(arg=>arg==='--check'),'Use --check or no argument');
  console.log(build(process.argv.includes('--check')));
}
module.exports={build};
