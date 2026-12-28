'use strict';
// A register lookup never interprets a room object as a Mood or material edit.
const {pathToFileURL}=require('node:url');
const {createHash}=require('node:crypto');
const fs=require('node:fs');
const path=require('node:path');
const M=require('../model.js');
const {model,room}=M;
const page=pathToFileURL(path.join(__dirname,'index.html')).href;
// Prints and their optional table publish separately. Validate on discovery
// or explicit use, never while starting unrelated commands.
const folders=new Map([['atelier','staged'],['observatory','observatory']]);
const installed=new Map();
function installedTable(edition,fail){
  if(!folders.has(edition))return null;
  if(installed.has(edition))return installed.get(edition);
  const dir=path.join(__dirname,folders.get(edition));
  const file=path.join(dir,'room.js'),record=path.join(dir,'manifest.json');
  if(!fs.existsSync(file)&&!fs.existsSync(record))return null;
  try{
    // Older portable Atelier copies may have only the generated room module.
    const manifest=fs.existsSync(record)?require(record):null;
    if(manifest){
      const source=fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n');
      if(createHash('sha256').update(source).digest('hex')!==manifest.files['room.js'])
        throw Error('Different published picker');
    }
    const data=require(file);
    if(!manifest&&!data)return null;
    if(!data||(!manifest&&edition==='observatory'))throw Error('Incomplete stage');
    const prints=path.join(__dirname,'..',edition,'index.json');
    const table=require('./staged/query.cjs').create(data,fs.existsSync(prints)?require(prints):null,edition,manifest);
    installed.set(edition,table);
    return table;
  }catch{
    const name=edition==='atelier'?'Atelier':'Observatory';
    if(fail)fail(edition.toUpperCase()+'_UNAVAILABLE','/objects/edition',
      'The '+name+' object table is invalid or does not match the installed prints. Republish the matching table.');
    return null;
  }
}
function tables(override){
  if(override!==undefined)return override?[override]:[];
  return [...folders.keys()].map(id=>installedTable(id)).filter(Boolean);
}
// A declared edition must agree with the picker, room and inspection indexes.
// If publication is incomplete, start from original records so accepted scores,
// names, assessments and comparison links cannot leak into the fallback.
function originalOnly(register){
  const rows=require('./objects.json').map(row=>({...row,verified:row.detail,status:'Original',
    study:register?.get(row.id)?.study??null,reason:row.evidence}));
  const byID=new Map(rows.map(row=>[row.id,row]));
  const groups=Object.freeze([...new Set(rows.map(row=>row.group))]);
  const count=Object.freeze({rows:rows.length,parts:rows.reduce((n,r)=>n+r.parts.length,0),
    groups:groups.length,effects:rows.filter(r=>!r.parts.length).length,accepted:0});
  return {rows,groups,count,get:id=>byID.get(id),study:()=>null,reviews:register?.reviews??{}};
}
function installedReview(){
  let register;
  try{
    register=require('./register.js');
    const review=register.reviews.edition;
    // Standalone study reviews are independent of a published room.
    if(review==null)return {R:register,edition:null};
    const edition=require('./edition.cjs').create(register);
    const inspection=require('../edition/inspection/schema.cjs');
    const roomFrames=require('../edition/frames/index.json');
    const indexOfViews=inspection.verify(require('../edition/inspection/frames/index.json'),roomFrames);
    if(!edition||!indexOfViews||roomFrames.sourceSHA256!==review.sourceSHA256||
       roomFrames.fixed.geometrySHA256!==review.geometrySHA256)throw Error('Mismatched room review');
    // Sample values are checked by the reader on use. Check all clock states
    // here so a missing entry cannot break a later original Mood resolution.
    if(edition.resolve)for(const {time} of M.entries)for(const lamp of ['off','on'])
      edition.resolve(M.resolve(M.create(time,lamp)));
    return {R:register,edition,inspection,roomFrames,indexOfViews};
  }catch{
    return {R:originalOnly(register),edition:null,unavailable:true};
  }
}
const {R,edition,inspection,roomFrames,indexOfViews,unavailable}=installedReview();
const reviewError='The accepted room review is unavailable. Republish the matching review, picker and frames.';
function zoom(id){
  const {targets:{width,height,views},lights,file,url}=inspection;
  const {point,label,surface,mmPerPixel}=indexOfViews.scale[id];
  const area={factor:1,rect:[0,0,width,height],name:'The observatory',check:'Locate the object in the full room.'};
  return [area,...views[id]].map(({factor,rect,name,check})=>({
    factor,rect:[...rect],name,check,width:rect[2]*factor,height:rect[3]*factor,
    ...(factor===1?{}:{scale:{point:[...point],label,surface,mmPerPixel:mmPerPixel/factor,widthMm:mmPerPixel*rect[2]}}),
    images:Object.keys(lights).map(frame=>{
      const r=factor===1?roomFrames.frames[frame]:indexOfViews.images[file({subject:id,frame,factor})];
      return {frame,webpSHA256:r.webpSHA256,
        image:new URL(url(id,frame,factor),page).href,url:page+'#item='+id+'&zoom='+factor+'&light='+frame};
    })
  }));
}
function comparison(id,p){
  const image=({label,src})=>({label,url:new URL(src,page).href});
  const view=page+'#item='+encodeURIComponent(id)+'&method='+encodeURIComponent(p.id);
  const pair={...p,view,left:image(p.left),right:image(p.right)};
  if(p.id==='macro'&&inspection){
    const tagged=indexOfViews.device!==undefined;
    const matched=tagged?require('./proofs/matched-device.json'):require('./proofs/matched.json');
    if(tagged||matched.device!==undefined)require('../edition/device.cjs').same(matched.device,indexOfViews.device);
    const {frame,settings}=matched;
    const name=path.basename(p.left.src),previous=matched.images[name];
    const current=indexOfViews.images[inspection.file({subject:id,frame,factor:18})];
    if(p.left.src!=='proofs/'+name||!name.endsWith(tagged?'-matched-device.webp':'-matched.webp')||
       previous?.subject!==id||previous.factor!==18||frame!=='0615-off'||settings.samples!==28||
       settings.samples!==indexOfViews.settings.samples||p.right.src!==inspection.url(id,frame,18))
      throw Error('Mismatched 18× comparison for '+id);
    if(tagged)pair.device={...matched.device};
    const zoomView=page+'#item='+id+'&zoom=18&light='+frame;
    Object.assign(pair.left,{view:zoomView+'&earlier=1',samples:settings.samples,webpSHA256:previous.webpSHA256});
    Object.assign(pair.right,{view:zoomView,samples:indexOfViews.settings.samples,webpSHA256:current.webpSHA256});
  }
  return pair;
}
const limits=Object.freeze({limit:50,defaultLimit:12,text:120});
const fields=['id','guide','section','ids','q','group','part',...(edition?['revisedPart']:[]),'minImportance','maxDetail','underTarget','reviewed','offset','limit'];
const own=(o,k)=>Object.hasOwn(o,k);
function summary(row,inspect=false){
  const {id,name,group,quantity,importance,detail,verified,target,status,study,studyPath,primary,userVisual,reviewVisual}=row;
  const subject=R.study(study);
  return {id,name,group,quantity,importance,detail,verified,target,status,study,...(studyPath?{studyPath}:{}),
    ...(row.draftDetail===undefined?{}:{draftDetail:row.draftDetail}),
    ...(row.revisedIdentity?{revisedIdentity:{...row.revisedIdentity}}:{}),
    ...((primary||inspect)&&subject?.takeaway?{takeaway:subject.takeaway}:{}),
    ...(primary?{userVisual,reviewVisual,concepts:(subject.methods??[]).map(m=>m.id)}:{})};
}
function index(override){
  const stages=tables(override);
  return {url:page,count:R.count,groups:R.groups,importance:R.reviews.importance,levels:R.reviews.levels,
    fields:[...new Set([...fields,...stages.flatMap(t=>t.fields)])],...limits,...(edition?{revised:edition.info}:{}),
    ...Object.fromEntries(stages.map(t=>[t.base.edition,{...t.index(),...limits}])),
    use:'Pass objects:{id:"atlas"} for evidence and native names. Use objects:{} to browse. Set offset to nextOffset until null.',
    guides:'For a study or its components add guide:"recipe" for the build steps or guide:"index" for investigation topics. Use guide:"section" with section set to one returned topic ID.',
    filters:unavailable?reviewError+' Only original objects and scores are shown.':
      'q searches ID, original and revised names and roles, and original parts. part matches one exact original name. '+
      (edition?'revisedPart matches one exact revised name. ':'')+
      'reviewed:true selects accepted items. maxDetail and underTarget use verified detail.'};
}
function query(p,fail,override){
  if(!p||typeof p!=='object'||![null,Object.prototype].includes(Object.getPrototypeOf(p)))
    fail('EXPECTED_OBJECT','/objects','Expected room object filters.');
  const invalid=(field,message,allowed)=>fail('INVALID_VALUE','/objects/'+field,message,allowed);
  let stage;
  if(own(p,'edition')){
    stage=override===undefined?installedTable(p.edition,fail):override;
    if(!stage||p.edition!==stage.base.edition){
      const options=tables(override).map(t=>t.base.edition);
      if(!options.length)fail('UNKNOWN_FIELD','/objects/edition','This copy has no staged object table.',[...fields]);
      invalid('edition','Choose an installed object table.',options);
    }
  }
  if(unavailable&&!stage){
    const key=['revisedPart','reviewed','maxDetail','underTarget'].find(k=>own(p,k))||
      (p.guide==='recipe'&&'guide');
    if(key)fail('REVIEW_UNAVAILABLE','/objects/'+key,reviewError);
  }
  const table=stage||R,allowed=stage?stage.fields:fields;
  const base={model,scene:room.id,...stage?.base};
  for(const key of Object.keys(p).sort()){
    if(!allowed.includes(key))fail('UNKNOWN_FIELD','/objects/'+key.replaceAll('~','~0').replaceAll('/','~1'),
      'Unknown room object filter.',[...allowed]);
  }
  function lookup(id,key){
    const row=table.get(id);
    if(!row)fail('UNKNOWN_ID','/objects/'+key,'Unknown room object ID.');
    return row;
  }
  if(own(p,'guide')||own(p,'section')){
    if(!own(p,'id'))fail('MISSING_FIELD','/objects/id','Choose one object ID for a study guide.');
    if(!own(p,'guide'))fail('MISSING_FIELD','/objects/guide','Use guide "section" with a topic ID.');
    if(Object.keys(p).some(key=>!['id','guide','section'].includes(key)))
      fail('ARGUMENTS','/objects/id','Use a study guide separately from list filters.');
    const row=lookup(p.id,'id');
    return {...base,...require('./guides.cjs').lookup(row,p,fail,roomFrames)};
  }
  if(own(p,'id')){
    if(Object.keys(p).length!==(stage?2:1))fail('ARGUMENTS','/objects/id','Use id alone. Use ids to filter a list.');
    const row=lookup(p.id,'id');
    if(stage)return {...base,...stage.summary(row,true)};
    const study=row.primary&&R.study(row.id);
    return {...base,...summary(row,true),role:row.role,evidence:row.evidence,reason:row.reason,source:row.source,
      ...(study?{methods:(study.methods??[]).map(m=>({...m})),...(inspection?{zoom:zoom(row.id)}:{}),
        comparisons:(study.comparisons??[]).filter(p=>p.id!=='macro'||inspection).map(p=>comparison(row.id,p))}:{}),
      ...(study?.experiment?{experiment:{title:study.experiment.title,
        url:new URL('../studies/'+study.path+'/'+study.experiment.path+'/index.html',page).href}}:{}),
      ...(edition?{revisedParts:[...edition.parts(row)],sharedSurface:edition.shared(row)}:{}),
      parts:[...row.parts],url:page+'#item='+encodeURIComponent(row.id)};
  }
  let ids;
  if(own(p,'ids')){
    if(!Array.isArray(p.ids)||!p.ids.length||p.ids.length>limits.limit||new Set(p.ids).size!==p.ids.length)
      invalid('ids','Choose 1 to '+limits.limit+' distinct room object IDs.');
    ids=new Set(p.ids.map((id,i)=>lookup(id,'ids/'+i).id));
  }
  for(const field of ['q','part','revisedPart'])if(own(p,field)&&
      (typeof p[field]!=='string'||!p[field].trim()||p[field].length>limits.text))
    invalid(field,'Use 1 to '+limits.text+' characters.');
  if(own(p,'group')&&!table.groups.includes(p.group))invalid('group','Choose a room group.',[...table.groups]);
  if(own(p,'status')&&!stage.statuses.includes(p.status))invalid('status','Choose a status from this table.',[...stage.statuses]);
  for(const [field,min,max] of [['minImportance',1,5],['maxDetail',1,5],
      ['offset',0,Number.MAX_SAFE_INTEGER],['limit',1,limits.limit]]){
    if(own(p,field)&&(!Number.isSafeInteger(p[field])||p[field]<min||p[field]>max))
      invalid(field,field==='offset'?'Use a nonnegative integer.':'Choose an integer from '+min+' to '+max+'.');
  }
  for(const field of ['underTarget','reviewed'])if(own(p,field)&&typeof p[field]!=='boolean')
    invalid(field,'Choose true or false.');
  const q=p.q?.trim().toLowerCase();
  const revisedMatch=p.revisedPart&&edition?.owning(p.revisedPart);
  const matches=table.rows.filter(r=>{
    const score=stage?r.detail:r.verified;
    return (!ids||ids.has(r.id))&&(!p.group||p.group===r.group)&&(!p.part||r.parts.includes(p.part))&&
      (!p.status||p.status===r.status)&&(!p.revisedPart||r.id===revisedMatch?.id)&&
      (!own(p,'minImportance')||r.importance>=p.minImportance)&&
      (!own(p,'maxDetail')||score!==null&&score<=p.maxDetail)&&
      (!own(p,'underTarget')||score!==null&&p.underTarget===(score<r.target))&&
      (!own(p,'reviewed')||p.reviewed===(r.status==='Accepted'))&&
      (!q||[r.id,r.name,r.role,r.revisedIdentity?.name,r.revisedIdentity?.role,...r.parts].some(s=>s?.toLowerCase().includes(q)));
  });
  const {offset=0,limit=limits.defaultLimit}=p;
  const items=matches.slice(offset,offset+limit).map(row=>stage?stage.summary(row):summary(row));
  const next=offset+items.length;
  return {...base,url:stage?stage.url:page,total:matches.length,count:items.length,offset,nextOffset:next<matches.length?next:null,items};
}
module.exports={query,index,limits,edition};
