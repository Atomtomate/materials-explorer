'use strict';
// A separate design study. No change to a published score, model, picking map or room frame.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const hash=b=>require('node:crypto').createHash('sha256').update(b).digest('hex');
const work=path.resolve(__dirname,'../../../.work/room_pass');
const here=s=>path.join(__dirname,s);
const native=s=>path.join(work,s);
const objects=require('../../inventory/objects.json'),studies=require('../../inventory/reviews.json').studies;
const prior=new Set(studies.flatMap(s=>[s.id,...Object.keys(s.findings)]));
const rest=objects.filter(o=>!prior.has(o.id));
const names=['desk','interior','sky'];
const notes=Object.assign({},...names.map(n=>require('./'+n+'.json')));
const views=['dawn','night','press'],stages=['base','pass'];
const source=n=>hash(fs.readFileSync(here(n),'utf8').replace(/\r\n/g,'\n'));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const base='e4bdd08624d79e919d94bc078b83f3e1d41e31eccc69b13fcc2182e4548e63b8';
function write(file,bytes,check) {
  const p=here(file);
  if(check) A(fs.readFileSync(p).equals(Buffer.from(bytes)),file+' is stale');
  else fs.writeFileSync(p,bytes);
}
const json=v=>JSON.stringify(v,null,2)+'\n';
async function prepare(pack,verify) {
  const archive=pack?{}:read(here('proofs.json'));
  let device,geometry;
  const changed=new Map();
  const selected=read(here('evidence/selected.json'));
  for(const s of studies){
    const r=selected[s.id];
    A.equal(r.geometrySHA256,base);
    A.equal(r.factor,18); A.equal(r.frame,'0615-off'); A(r.maxErrorPx<.003);
    A.equal(r.webpSHA256,hash(fs.readFileSync(here('evidence/'+s.id+'-18.webp'))));
  }
  for(const view of views) {
    for(const stage of stages) {
      const key=view+'-'+stage, file='evidence/'+key+'.webp';
      if(pack){
        const r=read(native(key+'.json')),png=fs.readFileSync(native(key+'.png'));
        A.equal(hash(png),r.pngSHA256);
        A.equal(hash(await sharp(png).removeAlpha().raw().toBuffer()),r.rgbSHA256);
        const bytes=await sharp(png).webp({quality:95,smartSubsample:true}).toBuffer();
        fs.mkdirSync(here('evidence'),{recursive:true});
        write(file,bytes,verify);
        archive[key]={...r,webpSHA256:hash(bytes)};
      }
      const q=archive[key], b=archive[view+'-base'],bytes=fs.readFileSync(here(file));
      A.equal(q.view,view); A.equal(q.stage,stage); A.equal(q.base,base);
      A.equal(q.samples,28); A.equal(q.seed,23); A.equal(q.settings['star-glass'].terminalDeg,-15);
      A.equal(q.document.mood.time,view==='night'?'00:00':'06:15');
      A.equal(q.fixed.geometrySHA256,stage==='base'?base:(geometry??=q.fixed.geometrySHA256));
      A.deepEqual(q.device,device??=q.device);
      A.deepEqual(q.sources,Object.fromEntries(['render',...(stage==='base'?[]:names)].map(n=>[n+'.py',source(n+'.py')])));
      // The turned magnifier base gains 96 samples on the same contact plane.
      const contacts=structuredClone(b.fixed.contacts);
      A.equal(Object.keys(contacts).length,6);
      if(stage==='pass')contacts['Magnifying glass'].points+=96;
      A.deepEqual(q.fixed.contacts,contacts);
      A(Object.values(contacts).every(c=>c.maxAbsGapMm<.00001));
      A(q.fixed.lampSaucerClearanceMm>22.7);
      A.equal(q.fixed.geometrySHA256,stage==='pass'?'0a73f56f83a73233f677a032b9c7984b6232abc5745ec85dc9f6aa7c02851be9':base);
      A.deepEqual(q.fixed.framing,b.fixed.framing);
      for(const field of ['samples','seed','document','rigSHA256','settings','registration','version'])A.deepEqual(q[field],b[field],key+' '+field);
      A.equal(hash(bytes),q.webpSHA256);
      const pic=await sharp(bytes).metadata();
      A.deepEqual([pic.width,pic.height],view==='press'?[1296,976]:[1664,936]);
      for(const [id,list] of Object.entries(q.changes)) {
        A(stage==='pass'&&notes[id]&&list.length,id);
        changed.set(id,new Set([...(changed.get(id)||[]),...list]));
      }
    }
    A.notEqual(archive[view+'-pass'].rgbSHA256,archive[view+'-base'].rgbSHA256);
  }
  A.equal(Object.keys(archive).length,6);
  A.equal(rest.length,150); A.equal(prior.size,52);
  A.deepEqual(Object.keys(notes).sort(),rest.map(o=>o.id).sort());
  A.equal(changed.size,130);
  for(const item of rest)A.equal(changed.has(item.id),item.group!=='Lighting',item.id);
  if(pack)write('proofs.json',json(archive),verify);
  return changed;
}

async function main(){
  const mode=process.argv[2]||'--check';
  A(['--pack','--check','--native','--json','--table'].includes(mode));
  const check=['--check','--native','--json'].includes(mode);
  const changed=await prepare(['--pack','--native'].includes(mode),check);
  const decisions=read(here('assessment.json'));
  const next=read(here('next.json'));
  for(const id of Object.keys(decisions))A(changed.has(id),id);
  const rows=rest.map(o=>{
    const edit=changed.has(o.id), count=changed.get(o.id)?.size||0;
    const draft=decisions[o.id]??o.detail;
    A(Number.isInteger(draft)&&draft>=o.detail&&draft<=Math.max(o.detail,o.target),o.id);
    A(notes[o.id].trim().length>12);
    const status=edit?'Reworked':o.group==='Lighting'?'Control':'Kept';
    return {id:o.id,group:o.group,name:o.name,importance:o.importance,before:o.detail,
            draft,target:o.target,status,count,note:notes[o.id],next:next[o.id]||''};
  });
  A.deepEqual(Object.keys(next).sort(),rows.filter(o=>o.draft<o.target).map(o=>o.id).sort());
  const quoted=x=>'"'+String(x).replaceAll('"','""')+'"';
  const lines=[Object.keys(rows[0]),...rows.map(r=>Object.values(r))];
  write('entries.js',"'use strict';\nwindow.surroundings = "+JSON.stringify(rows)+";\n",check);
  write('objects.csv',lines.map(l=>l.map(quoted).join(',')).join('\r\n')+'\r\n',check);
  if(mode==='--json') console.log(JSON.stringify(rows));
  else console.log({rows:rows.length,reworked:changed.size,kept:rows.filter(r=>r.status==='Kept').length,
    controls:rows.filter(r=>r.status==='Control').length,advanced:rows.filter(r=>r.draft>r.before).length,
    belowTarget:rows.filter(r=>r.draft<r.target).map(r=>r.id)});
}
main().catch(e=>{console.error(e);process.exitCode=1;});
