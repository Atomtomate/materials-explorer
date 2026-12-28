'use strict';
// Keep the evidence of past experiments independent of whichever room
// is currently installed. No viewing copy enters the renderer. Keep small
// light group images lossless so even the weak returns stay inspectable.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const S=require('../trial/stage.cjs');
const files=new Map();
const groups=[
  ['desk','shadows3',13,'0615-off',['all','fan','slats','high','mid','right','fill']],
  ['shelves','shadows4',10,'0615-off',['all','fan','slats','high','mid','right','fill']],
  ['atlas','shadows5',16,'0000-on',['all','front','rear','pool','fall','sheet','spot','main','bounced','fill']]
];
for(const [group,dir,samples,frame,ids] of groups){
  for(const id of ids){
    files.set(group+'-'+id,{source:dir+'/'+(id==='all'?'':'light-')+id+'.png',
      type:'light group',study:'ch09',frame,samples,lossless:true});
  }
}
for(const [id,study,frame] of [
  ['mist','ch08b','0615-off'],['crystal','ch09a','0615-off'],
  ['flint','ch09b','0615-off'],['reflection','ch09e','1915-off']
]){
  files.set(id,{source:'prints/'+study+'/'+frame+'.png',study,type:'design iteration',frame,lossless:false});
}
const wickTests={wicks:[0,3,5],reflector:['all','low','core'],flame:['emit','without'],diffuse:['shield']};
const wickId=step=>typeof step==='number'?'wick-'+step:'reflect-'+step;
for(const [group,steps] of Object.entries(wickTests))for(const stops of steps){
  const filename=typeof stops==='number'?'stops-'+stops:stops;
  files.set(wickId(stops),{source:'prints/ch10/research/'+group+'/'+filename+'.png',
    type:'wick test',study:'ch10',stops,frame:'0000-on',samples:20,lossless:false});
}
for(const [id,suffix] of [['dawn','-paint'],['direct',''],['bypass','-unshaded-paint'],['field','-shelter']]){
  files.set(id,{source:'prints/ch10/final/0615-off'+suffix+'.png',
    type:'first light',study:'ch10',frame:'0615-off',samples:48,lossless:false});
}
const skies={afterglow:['control','half','thin','blue'],twilight:['gold','saffron']};
const groupsAt={chair:'0615-off',arch:'0000-on'};
const gains=['source','light-unity','light-group','light-half-stop','light-one-stop','light-predicted','actual'];
const dusk='1945-on',lab='prints/ch10/research/';
for(const [run,ids] of Object.entries(skies))for(const id of ids){
  files.set('sky-'+id,{source:lab+run+'/'+dusk+'/'+id+'.png',study:'ch10',type:'horizon',
    frame:dusk,samples:20,lossless:true});
}
for(const [group,frame] of Object.entries(groupsAt))for(const id of gains){
  files.set(group+'-'+id,{source:lab+'fill/'+group+'/'+id+'.png',study:'ch10',type:'fill',
    frame,samples:32,lossless:true});
}
function records(root){
  const archive={};
  const get=(...parts)=>S.json(path.join(root,lab,...parts));
  const frame=id=>S.json(path.join(root,'prints/ch10/final',id+'.json'));
  const hashes={};
  const sky=frame(dusk);
  const colours=get(dusk+'-sky.json');
  assert.equal(colours.frame,dusk);
  archive.sky={hours:dusk,colours,settings:{}};
  for(const [run,ids] of Object.entries(skies)){
    const info=get(run,dusk,'images.json');
    assert.deepEqual(info.params,sky.pass.rig.sky);
    assert.deepEqual([info.stageSHA256,info.seed,info.samples,info.width,info.device.backend],
      [sky.plan.stageSHA256,23,20,1344,sky.plan.backend]);
    assert.deepEqual(Object.keys(info.tests),ids);
    for(const id of ids){
      const key='sky-'+id;
      hashes[key]=info.tests[id].sha256;
      archive.sky.settings[key]=info.tests[id].params;
      assert(colours.results[run+'-'+id].length===3);
    }
  }
  archive.fill={};
  for(const [name,id] of Object.entries(groupsAt)){
    const dir='fill/'+name;
    const info=get(dir,'index.json');
    const result=get(dir,'metrics.json');
    const packed=frame(id);
    assert.deepEqual([info.frame,info.seed,info.samples,info.inputSHA256,info.geometry,info.device.backend],
      [id,23,32,packed.blendSHA256,packed.pass.fixed.geometrySHA256,packed.plan.backend]);
    assert.deepEqual([result.frame,result.panel,result.crop],[id,info.panel,info.crop]);
    assert(result.tests.unity.peak<=1);
    archive.fill[name]={gain:info.gains,power:info.power,result};
    for(const gain of gains)hashes[name+'-'+gain]=info.files[gain+'.png'];
  }
  return {hashes,archive};
}
const pathFor=(folder,name)=>path.join(folder,name+'.webp');
const target=path.resolve(__dirname,'../lighting/evidence');
function ledger(root){
  const trials=[];
  let control;
  for(const [group,steps] of Object.entries(wickTests)){
    const {trials:batch,...setup}=S.json(path.join(root,'prints/ch10/research',group,'wicks.json'));
    assert.deepEqual(batch.map(t=>t.stops),steps);
    if(!control)control=setup;
    else assert.deepEqual(setup,control);
    trials.push(...batch);
  }
  assert.equal(control.geometry,S.json(path.join(root,'prints/ch10/Room.json')).fixed.geometrySHA256);
  const midnight=S.json(path.join(root,'prints/ch10/final/0000-on.json'));
  assert.equal(midnight.blendSHA256,control.inputSHA256);
  const dawn=S.json(path.join(root,'prints/ch10/final/0615-off.json'));
  assert.equal(control.geometry,dawn.pass.fixed.geometrySHA256);
  return {...control,trials,dawn:{
    dawn:dawn.printSHA256,direct:dawn.pngSHA256,
    bypass:dawn.controls.printSHA256,field:dawn.controls.shelterSHA256
  }};
}
async function archive(){
  const root=path.dirname(S.base),wicks=ledger(root);
  const pictures={};
  const {hashes,archive:trials}=records(root);
  fs.mkdirSync(target,{recursive:true});
  for(const [name,info] of files){
    const original=fs.readFileSync(path.join(root,info.source));
    const hash=S.hash(original);
    if(info.type==='wick test'){
      const trial=wicks.trials.find(t=>t.stops===info.stops);
      assert.equal(hash,trial.sha256);
    }
    if(info.type==='first light')assert.equal(hash,wicks.dawn[name]);
    if(['fill','horizon'].includes(info.type))assert.equal(hash,hashes[name],name);
    const image=sharp(original).removeAlpha();
    const {width,height}=await image.metadata();
    const bytes=await image.webp(info.lossless?{lossless:true,effort:4}:{quality:95,effort:5,smartSubsample:true}).toBuffer();
    if(info.lossless){
      const same=await sharp(bytes).removeAlpha().raw().toBuffer();
      assert.equal(S.hash(same),S.hash(await sharp(original).removeAlpha().raw().toBuffer()));
    }
    fs.writeFileSync(pathFor(target,name),bytes);
    pictures[name]={...info,width,height,sourceSHA256:hash,webpSHA256:S.hash(bytes)};
  }
  S.write(path.join(target,'index.json'),{type:'Star Glass lighting experiments',trials,
    wicks:{geometry:wicks.geometry,seed:wicks.seed,frame:wicks.inputSHA256,backend:wicks.device.backend,
      variants:wicks.trials.map(({stops,cameraEmission})=>({id:wickId(stops),
        settings:typeof cameraEmission==='number'?{peak:cameraEmission,returning:26,taper:false}:cameraEmission}))},
    pictures});
}
async function check(){
  const saved=S.json(path.join(target,'index.json'));
  assert.deepEqual(Object.keys(saved.pictures),[...files.keys()]);
  for(const {id,settings} of saved.wicks.variants){
    assert.equal(files.get(id).type,'wick test');
    assert(settings.peak>0&&settings.returning>0);
    assert.equal(settings.taper,['core','emit','without','shield'].map(wickId).includes(id));
  }
  assert.deepEqual(saved.wicks.variants.map(item=>item.id),Object.values(wickTests).flat().map(wickId));
  assert.deepEqual(Object.keys(saved.trials.sky.settings),Object.values(skies).flat().map(i=>'sky-'+i));
  for(const name of Object.keys(groupsAt)){
    const {result}=saved.trials.fill[name];
    assert.equal(result.frame,groupsAt[name]);
    assert(result.tests.unity.peak<=1&&result.tests.change.meanAbsolute>0);
    assert.deepEqual(Object.keys(result.results),gains);
  }
  for(const [name,expected] of files){
    const {width,height,sourceSHA256,webpSHA256,...props}=saved.pictures[name];
    assert.deepEqual(props,expected);
    assert.match(sourceSHA256,/^[a-f0-9]{64}$/);
    const bytes=fs.readFileSync(pathFor(target,name));
    assert.equal(S.hash(bytes),webpSHA256);
    const image=await sharp(bytes).metadata();
    assert.deepEqual([image.width,image.height],[width,height]);
  }
  console.log('Verified',files.size,'lighting trials.');
}
module.exports={files,check};
if(require.main===module){
  (async()=>{
    if(process.argv[2]==='--archive')await archive();
    else assert(!process.argv[2],'Run without arguments to check the saved trials.');
    await check();
  })().catch(e=>{console.error(e);process.exitCode=1;});
}
