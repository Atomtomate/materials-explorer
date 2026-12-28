#!/usr/bin/env node
'use strict';
// Run from Studio. Only crops with a matching render log can be published.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {views,trials,history,motion,cards}=require('./fitting-data.js').lampFittings;
const studio=path.resolve(__dirname,'../../..');
const output=path.join(__dirname,'evidence/fitting');
const work=path.join(studio,'.work/study-reading_lamp/spring/plates');
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const record=path.join(output,'measurements.json');
const section=path.join(output,'section.js');
const samples={};
const lock=path.join(output,'sources.json');
// Keep a small, portable lock on just the lamp code. The stand-alone
// reader deliberately excludes the room and the changing inventory.
function sources() {
  const local=path.join(__dirname,'examples/fitting');
  const current='__init__ arch barrel caps die drawing drum enamelling engraving graduations hardware laminate metal optics pedestal poise shoulder study sweep touch trial turning vitreous'.split(' ');
  const qa='balance bearings check fit render replay section switch'.split(' ');
  const parent='forming glaze machining spindle study surfaces'.split(' ');
  function signature(folder,names) {
    const files=Object.fromEntries(names.map(s=>s+'.py').sort().map(key=>[
      key,digest(fs.readFileSync(path.join(folder,key),'utf8').replace(/\r\n/g,'\n'))
    ]));
    return {files,sha256:digest(Object.entries(files).map(([k,v])=>v+'  '+k+'\n').join(''))};
  }
  const ids=[...current,...qa];
  assert.deepEqual(fs.readdirSync(local).filter(v=>v.endsWith('.py')).sort(),ids.map(v=>v+'.py').sort());
  const builder=signature(local,current);
  const study=signature(local,ids);
  return {builder,fixture:signature(local,qa),base:signature(__dirname,parent),combined:study.sha256};
}
function identification(id){
  const found=/^(?:(?:pilot|fine)-)?(bench|dawn|night|motion)-([a-z]+)-([a-z-]+)$/.exec(id);
  assert(found,id);
  const [,light,gate,trial]=found;
  return {light,gate,trial};
}
async function encode(name) {
  const raw=read(path.join(work,name+'.json'));
  const png=fs.readFileSync(path.join(work,name+'.png'));
  assert.equal(raw.name,name);
  assert.equal(digest(png),raw.pngSHA256,name);
  assert.equal(raw.engine,'CYCLES');
  const pose=motion.find(m=>m.beam===name||m.off===name||m.clutch===name);
  let fixedRoom;
  if(raw.beam){
    const fixture=structuredClone(raw.fixture);
    const lamp=fixture.lights['Reading lamp'];
    assert.equal(raw.beam.panelW,lamp[2]);
    assert.equal(raw.beam.state,name===pose.off?'off':'on');
    lamp[2]=0;
    fixedRoom=digest(JSON.stringify(fixture));
  }
  let cardRoom;
  if(raw.card){
    const fixture=structuredClone(raw.fixture);
    const strip=fixture.lights['Narrow card'];
    assert.equal(strip[1],'AREA');
    assert(Math.abs(strip[2]-4250)<.01,'Changed narrow card power');
    assert.deepEqual(strip.slice(3,5),[9,58]);
    assert(strip[5].every((v,k)=>Math.abs(v-[.91,.956,1][k])<.000001));
    for(let i=0;i<3;i++)assert(Math.abs(strip[0][i][3]-raw.card.centreMm[i])<.0001);
    delete fixture.lights['Narrow card'];
    cardRoom=digest(JSON.stringify(fixture));
  }
  assert.equal(raw.angle,pose?.angle||0);
  assert.equal(raw.seed,23);
  assert.equal(raw.denoise,true);
  assert.equal(raw.ev,1);
  assert(raw.registration.maxErrorPx<.01);
  const {trial}=identification(name);
  const fixture=raw.fixture?digest(JSON.stringify(raw.fixture)):null;
  if (!name.startsWith('pilot-')) {
    assert.ok(fixture,'Missing camera and lights');
    const reachMm={short:70,long:82}[identification(name).gate]||76;
    assert.deepEqual(raw.settings,{angleDeg:pose?.angle||0,finish:'brass',reachMm,shade:'bell'});
    if(['revised','proposal','diecut','foilfit','direct','glassfit','silverfit','middlefit','highfit',
        'archfit','bowfit','loopfit'].includes(trial))
      assert(raw.treatment.includes('burnished')||raw.treatment.includes('tinted'),name);
    else assert.equal(raw.treatment,trial,name);
  }
  const settings={quality:95,effort:6,smartSubsample:true};
  const data=await sharp(png).removeAlpha().webp(settings).toBuffer();
  const file=path.join(output,name+'.webp');
  if(fs.existsSync(file)){
    assert.equal(digest(fs.readFileSync(file)),digest(data),name+' changed. Keep the existing proof and use a new version.');
  }else fs.writeFileSync(file,data);
  return {...identification(name),renderer:raw.blender,backend:raw.device.backend,
    width:raw.width,height:raw.height,spp:raw.samples,seed:raw.seed,denoised:raw.denoise,
    transform:raw.view,look:raw.look,exposure:raw.ev,registrationErrorPx:raw.registration.maxErrorPx,
    fixture,recipe:raw.treatment||trial,reachMm:raw.settings?.reachMm||76,
    ...(pose ? {angleDeg:raw.angle,beam:raw.beam,fixedRoom}:{}),
    ...(cardRoom ? {card:raw.card,cardRoom}:{}),
    sourcePNG:digest(png),webp:digest(data)};
}
function match(a,b,{compareSampling=false}={}){
  const same=['light','gate','backend','renderer','width','height','seed',
              'denoised','transform','look','exposure','reachMm'];
  if(!compareSampling)same.push('spp');
  for(const key of same)assert.equal(a[key],b[key],key+' differs');
  if(a.fixture&&b.fixture)assert.equal(a.fixture,b.fixture,'Camera or lights differ');
  assert.notEqual(a.webp,b.webp,'Duplicate evidence');
}
async function inspect(name){
  const b=fs.readFileSync(path.join(output,name+'.webp'));
  const item=samples[name];
  assert(item&&digest(b)===item.webp,name+' mismatched proof');
  const meta=await sharp(b).metadata();
  assert.equal(meta.width,item.width,name);
  assert.equal(meta.height,item.height,name);
  assert.equal(meta.format,'webp');
  return b.length;
}
function validateSection(publish){
  const cut=publish ? read(path.resolve(work,'../section.json')) : require(section).lampSection;
  assert.equal(cut.recipe,samples['dawn-macro-revised'].recipe,'Section from another fitting');
  assert.equal(cut.step,.02);
  assert.equal(cut.angleDeg,255);
  assert(cut.roomMm.every((value,k)=>Math.abs(value-[442.84,235.08,-18.42][k])<.1));
  assert.equal(cut.rows.length,321);
  let gold=0;
  for(const [j,row] of cut.rows.entries()){
    const [z,inside,rear,silver,glass,base,tip]=row;
    assert(Math.abs(z+3.2-.02*j)<.00001);
    assert(inside<rear&&rear<silver&&silver<glass);
    assert(Math.abs(silver-rear-.041)<.0001);
    assert(63-100*(inside-51+.25*(z-1.6))<164,'Section crop at rear');
    assert(63-100*((tip??glass)-51+.25*(z-1.6))>0,'Section crop at front');
    if(base===null)assert.equal(tip,null);
    else {
      assert(silver<base&&base<glass&&glass<tip);
      gold++;
    }
  }
  assert(gold>270&&gold<280);
  if(publish)fs.writeFileSync(section,
    '// From examples/fitting/section.py. Radial intersections in mm.\n'+
    "(typeof window==='undefined'?module.exports:window).lampSection="+JSON.stringify(cut)+';\n');
}
async function main(){
  const argv=process.argv.slice(2);
  if(argv[0]==='--sources'){
    const {builder,combined,base}=sources();
    console.log('Private builder',builder.sha256,'with QA',combined,'shared lamp stock',base.sha256);
    return;
  }
  assert(argv.length===0||['--publish','--draft','--plan'].includes(argv[0]));
  const pairs=[...views.flatMap(v=>v.photos.map(p=>[p.old,p.img,p.spp])),
               ...cards.map(p=>[p.old,p.img,32]),
               ...trials.flatMap(t=>t.tests.map(([label,img])=>[t.old,img,t.old.startsWith('pilot-')?20:28])),
               ...['part','whole'].map(g=>['dawn-'+g+'-release','dawn-'+g+'-proposal',28]),
               ['dawn-macro-glassfit','dawn-macro-highfit',28],
               ['dawn-macro-release','dawn-macro-revised',28],
               ['fine-dawn-macro-release','fine-dawn-macro-revised',112],
               ['dawn-part-archfit','dawn-part-bowfit',28],
               ['dawn-part-archfit','dawn-part-loopfit',28],
               ...history.flatMap(([a,...others])=>others.map(b=>['pilot-'+a,'pilot-'+b,20]))];
  for(let i=pairs.length-1;i>0;i--)
    if(pairs.findIndex(p=>p[0]===pairs[i][0]&&p[1]===pairs[i][1])!==i)pairs.splice(i,1);
  const files=[...new Set([...pairs.flatMap(([a,b])=>[a,b]),...motion.flatMap(m=>[m.beam,m.off,m.clutch])])];
  if(argv[0]==='--plan'){
    const batches={};
    for (const name of files){
      const {light,gate,trial}=identification(name);
      const pilot=name.startsWith('pilot-');
      const batch=(pilot?'pilot-':name.startsWith('fine-')?'fine-':'')+light;
      (batches[batch]??=[]).push(light+':'+gate+':'+trial);
    }
    for(const [id,jobs] of Object.entries(batches)){
      const options=id.startsWith('pilot-')?'--tag pilot --width 1116 --factor 13 --samples 20':
           id.startsWith('fine-')?'--tag fine --samples 112':
           (id==='bench'||id==='motion')?'--width 1440 --samples 32':'--samples 28';
      console.log('python -B -u -m cycles_device -m scenes.studies.reading_lamp.examples.fitting.render',
        options,jobs.join(' '));
    }
    return;
  }
  if(argv[0]){
    fs.mkdirSync(output,{recursive:true});
    for(const name of files){
      if(argv[0]==='--draft'&&(!fs.existsSync(path.join(work,name+'.json'))||
          fs.existsSync(path.join(output,name+'.webp')))) continue;
      samples[name]=await encode(name);
    }
    if(argv[0]==='--draft'){
      console.log('Prepared',Object.keys(samples).length,'new local proofs. No release log written.');
      return;
    }
  }else Object.assign(samples,read(record));
  assert.deepEqual(Object.keys(samples).sort(),[...files].sort());
  const finished=files.filter(key=>!key.startsWith('pilot-')).map(k=>samples[k]);
  assert.ok(finished.every(report=>report.fixture&&report.fixture.length===64));
  assert.equal(new Set(finished.filter(report=>report.trial==='revised').map(report=>report.recipe)).size,1,
               'Mixed revisions');
  assert.equal(new Set(finished.map(report=>report.backend)).size,1,'Mixed backend');
  let size=0;
  for(const name of files)size+=await inspect(name);
  for(const [a,b,spp] of pairs){
    match(samples[a],samples[b]);
    assert.equal(samples[a].spp,spp,a);
  }
  for(const stamp of ['release','revised']){
    const base=samples['dawn-macro-'+stamp],high=samples['fine-dawn-macro-'+stamp];
    assert.equal(base.recipe,high.recipe);
    assert.equal(base.fixture,high.fixture);
    assert.equal(base.spp,28);
    assert.equal(high.spp,112);
    match(base,high,{compareSampling:true});
  }
  const middle=samples[cards.find(p=>p.angle===0).img].card;
  const axis=c=>c.centreMm.map((x,k)=>x-c.targetMm[k]);
  const [u,v,w]=axis(middle);
  for(const p of cards)for(const id of [p.old,p.img]){
    const {card,cardRoom}=samples[id];
    assert.equal(cardRoom,samples['bench-rose-release'].fixture,'Changed bench or camera');
    assert.deepEqual(card.targetMm,middle.targetMm);
    assert.equal(card.angleDeg,p.angle);
    const [x,y,z]=axis(card),a=p.angle*Math.PI/180;
    assert(Math.abs(Math.hypot(x,y,z)-117)<.0001,'Card distance changed');
    assert(Math.abs(y-v)<.0001);
    assert(Math.abs(x-u*Math.cos(a)-w*Math.sin(a))<.0001);
    assert(Math.abs(z+u*Math.sin(a)-w*Math.cos(a))<.0001);
  }
  const power=new Set();
  for(const p of motion){
    const beam=samples[p.beam],joint=samples[p.clutch];
    const off=samples[p.off];
    for(const entry of [beam,joint,off]){
      assert.equal(entry.angleDeg,p.angle);
      assert.equal(entry.spp,32);
    }
    assert.equal(joint.fixture,samples[motion[1].clutch].fixture,'Different joint light or camera');
    for(const [coordinates,values,tolerance] of [
        [beam.beam.hitMm,p.hit,.01],[beam.beam.lens.flat(),p.path.flat(),.000006]]){
      assert.equal(coordinates.length,values.length);
      coordinates.forEach((v,i)=>assert(Math.abs(v-values[i])<tolerance,p.id+' '+v+' vs '+values[i]));
    }
    assert.equal(beam.fixedRoom,off.fixedRoom,'Altered rig or camera');
    assert(beam.fixedRoom&&beam.fixedRoom.length===64);
    assert.deepEqual(off.beam.readings,[0,0,0,0]);
    assert.deepEqual(beam.beam.hitMm,off.beam.hitMm);
    assert.deepEqual(beam.beam.lens,off.beam.lens);
    assert.equal(beam.beam.readings[0],18);
    assert.equal(beam.beam.readings[1],18);
    assert(Math.abs(beam.beam.readings[2]-2.124)<.00001);
    assert.equal(beam.beam.readings[3],beam.beam.panelW);
    assert.notEqual(beam.webp,off.webp,'Duplicate beam images');
    power.add(beam.beam.panelW);
    assert(beam.beam.panelW>0);
  }
  assert.equal(power.size,1,'Reading light intensity changed');
  validateSection(argv[0]==='--publish');
  const sourceLock=sources();
  if(argv[0]==='--publish'){
    fs.writeFileSync(record,JSON.stringify(samples,null,2)+'\n');
    fs.writeFileSync(lock,JSON.stringify(sourceLock,null,2)+'\n');
  } else assert.deepEqual(sourceLock,read(lock),'Lamp sources differ from the local proof set');
  console.log(pairs.length+' matched pairs, '+motion.length+' page hits, '+files.length+' unique WebPs, '+size+' bytes. Backend',
    [...new Set(Object.values(samples).map(o=>o.backend))].join(', '));
}
main().catch(e=>{console.error(e);process.exitCode=1;});
