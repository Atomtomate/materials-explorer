'use strict';
// Study notes are published independently of the object register. A request
// selects a registered study and a document kind, never a path or a link.
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const folders=new Map([['star-glass','star_glass'],['reading-lamp','reading_lamp'],['atlas','atlas']]);
const examples=new Map([['star-glass','vitreous'],['reading-lamp','fitting']]);
const kinds=['recipe','index','section'];
const studies=path.resolve(__dirname,'../studies');

function read(folder,file){
  try{
    // Keep an omitted study, a linked directory or an incomplete publication
    // from exposing the contents of another file.
    if(!fs.lstatSync(studies).isDirectory()||!fs.lstatSync(folder).isDirectory()||
       !fs.lstatSync(file).isFile())return null;
    return fs.readFileSync(file,'utf8').replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n');
  }catch(e){
    if(['ENOENT','ENOTDIR','EACCES','EPERM'].includes(e.code))return null;
    throw e;
  }
}

// The nested editions also import the original study. Only the closed
// mapping above can select a Python file. No request or manifest supplies a path.
function assembly(study,room){
  const {createHash}=require('node:crypto');
  const hash=s=>createHash('sha256').update(s).digest('hex');
  const valid=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
  const record=o=>o&&Object.getPrototypeOf(o)===Object.prototype;
  const revision=room.sources?.revisions?.[study],files=revision?.files,settings=room.defaults?.[study];
  const invalid=()=>{throw Error('Unverified room assembly for '+study);};
  if(room.edition!=='studies'||!valid(room.fixed?.geometrySHA256)||
     !record(files)||!valid(files['study.py'])||hash(JSON.stringify(files))!==revision.sha256||
     hash(JSON.stringify(room.sources))!==room.sourceSHA256||!record(settings)||!Object.keys(settings).length||
     !Object.values(settings).every(v=>v===null||typeof v==='string'||typeof v==='boolean'||Number.isFinite(v)))invalid();
  const folder=folders.get(study),example=examples.get(study);
  const nested=Object.keys(files).some(key=>key.startsWith('examples/'));
  if(nested&&!example)invalid();
  const prefix=nested?'examples/'+example+'/':'';
  const entry=prefix+'study.py';
  if(!valid(files[entry])||Object.entries(files).some(([key,digest])=>!valid(digest)||
      !key.split('/').every(part=>/^[\w-][\w.-]*$/.test(part))||
      (key.startsWith('examples/')&&!key.startsWith(prefix))||(key.endsWith('/study.py')&&key!==entry)))invalid();
  // The study root was checked when reading the guide. Do not follow a
  // redirected example directory, even if its contents have the same digest.
  let local=path.join(studies,folder);
  if(nested)for(const dir of ['examples',example]){
    local=path.join(local,dir);
    if(!fs.lstatSync(local,{throwIfNoEntry:false})?.isDirectory())invalid();
  }
  const file=path.join(local,'study.py');
  if(!fs.lstatSync(file,{throwIfNoEntry:false})?.isFile()||
     hash(fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n'))!==files[entry])invalid();
  const relative='studies/'+folder+'/'+entry;
  return {module:'scenes.'+relative.slice(0,-3).replaceAll('/','.'),path:relative,url:pathToFileURL(file).href,
    settings:{...settings},fileSHA256:files[entry],revisionSHA256:revision.sha256,
    roomSourceSHA256:room.sourceSHA256,roomGeometrySHA256:room.fixed.geometrySHA256};
}

// Keep subheadings, examples and their local asset links with their topic.
// The index contains headings only. Repeated titles get distinct stable IDs.
function topics(lines){
  const sections=[],used=new Set();
  let fence='';
  for(const [start,line] of lines.entries()){
    const marker=/^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
    if(fence){
      if(marker?.[1].startsWith(fence)&&!marker[2].trim())fence='';
      continue;
    }
    if(marker){fence=marker[1];continue;}
    const title=/^ {0,3}##[ \t]+(.+)$/.exec(line)?.[1].replace(/[ \t]+#+[ \t]*$/,'').trim();
    if(!title)continue;
    const base=title.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase()
      .replace(/[^a-z0-9]+/g,'-').slice(0,100).replace(/^-|-$/g,'')||'section';
    let id=base;
    for(let n=2;used.has(id);n++)id=base+'-'+n;
    used.add(id);
    sections.push({id,title,start});
  }
  return sections;
}

function lookup({id,study},p,fail,room){
  const {guide,section}=p;
  if(!kinds.includes(guide))
    fail('INVALID_VALUE','/objects/guide','Choose a study guide lookup.',[...kinds]);
  if(guide==='section'){
    if(!Object.hasOwn(p,'section'))fail('MISSING_FIELD','/objects/section','Choose an ID from guide "index".');
    if(typeof section!=='string'||section.length>120||!/^([a-z0-9]+-)*[a-z0-9]+$/.test(section))
      fail('INVALID_VALUE','/objects/section','Use a topic ID from guide "index".');
  }else if(Object.hasOwn(p,'section')){
    fail('ARGUMENTS','/objects/section','Use a topic ID only with guide "section".');
  }
  const name=folders.get(study);
  if(!name)fail('INVALID_VALUE','/objects/id','Choose a study or one of its components.',[...folders.keys()]);
  const doc=guide==='recipe'?'AGENT-GUIDE.md':'INVESTIGATION.md';
  const folder=path.join(studies,name),file=path.join(folder,doc);
  const source={id,study,guide,path:'studies/'+name+'/'+doc,url:pathToFileURL(file).href};
  const text=read(folder,file);
  if(!text?.trim())return {...source,available:false};
  if(guide==='recipe')return {...source,available:true,text,...(room?{assembly:assembly(study,room)}:{})};
  const lines=text.split('\n'),sections=topics(lines);
  if(!sections.length)return {...source,available:false};
  if(guide==='index')return {...source,available:true,sections:sections.map(({id,title})=>({id,title}))};
  const i=sections.findIndex(s=>s.id===section);
  if(i<0)fail('UNKNOWN_ID','/objects/section','Unknown topic. Check the current guide "index".');
  const {title,start}=sections[i];
  return {...source,available:true,section,title,text:lines.slice(start,sections[i+1]?.start).join('\n').trimEnd()};
}
module.exports={lookup};
