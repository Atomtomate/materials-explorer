'use strict';
// node scenes/edition/qa/desk.cjs [--measure OFF.webp ON.webp BULB.webp]
// node scenes/edition/qa/desk.cjs --appearance OFF ON
// Recheck the public 28 December receipt, or meter a new pair and 18× close-up.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const inspections=require('../inspection/schema.cjs');
const {hash,targets}=inspections;
const {sample}=require('../../trial/sample.cjs');
const inventory=path.resolve(__dirname,'../../inventory');
const read=name=>fs.readFileSync(path.join(inventory,name),'utf8');
const receipt='09406a3e83336d1563c2e1c91857ad194d3bbffb29bca0bb1bce93f820a68d2e';
const views=[
  ['globe-field-2.webp','star-glass','0615-off',2,'Interior reopened'],
  ['lamp-lining-6.webp','reading-lamp','0615-off',6,'Shade reopened'],
  ['lamp-bulb-18.webp','reading-lamp','0000-on',18,'Midnight light'],
  ['atlas-volume-2.webp','atlas','0615-off',2,'Book retained'],
  ['desk-dawn.webp',null,'0615-off',1],
  ['desk-dark.webp',null,'0000-off',1],
  ['desk-light.webp',null,'0000-on',1]
];

function history({studies,edition}){
  let zoom;
  for(const id of new Set(views.map(v=>v[1]).filter(Boolean))){
    const study=studies.find(s=>s.id===id);
    const dated=views.filter(v=>v[1]===id);
    for(const [name,,,,event] of dated){
      assert(study?.history.some(h=>h.date==='2026-12-28'&&h.event===event&&h.note?.trim()&&h.proof==='proofs/'+name),
        'Missing historical proof for '+event);
    }
    const visual=study.reviewVisual;
    if(!visual)continue;
    if(study.status==='Accepted'){
      // Before publication a score can refer to the macro pair alone.
      if(!edition&&visual.proof===undefined)continue;
      const task=inspections.jobs().find(({subject,frame,factor})=>
        subject===id&&visual.proof===inspections.url(subject,frame,factor));
      assert(task,'Expected a registered inspection for '+id);
      assert(edition,'Missing approved room for '+id);
      if(!zoom){
        const room=JSON.parse(read('../edition/frames/index.json'));
        assert.equal(room.sourceSHA256,edition.sourceSHA256,'Different reviewed sources');
        assert.equal(room.fixed.geometrySHA256,edition.geometrySHA256,'Different reviewed geometry');
        zoom=inspections.verify(JSON.parse(read('../edition/inspection/frames/index.json')),room);
      }
      const bytes=fs.readFileSync(path.join(inventory,visual.proof));
      assert.equal(hash(bytes),zoom.images[inspections.file(task)].webpSHA256,'Changed inspection for '+id);
      continue;
    }
    if(!visual.proof)continue;
    assert.match(visual.proof,/^proofs\/[a-z0-9-]+\.(?:png|webp)$/);
    assert(fs.statSync(path.join(inventory,visual.proof)).isFile());
    const published=views.find(([file])=>visual.proof==='proofs/'+file);
    if(published)assert.equal(published[1],id,'Misassigned draft proof for '+id);
  }
}

async function images(index){
  assert.equal(index.backend,'CUDA');
  assert.equal(index.samples,28);
  assert.deepEqual(Object.keys(index.images).sort(),views.map(v=>v[0]).sort());
  const files={};
  for(const [name,subject,frame,factor] of views){
    const r=index.images[name],bytes=fs.readFileSync(path.join(inventory,'proofs',name));
    assert.deepEqual([r.subject,r.frame,r.factor],[subject,frame,factor],name);
    assert.equal(hash(bytes),r.webpSHA256,'Changed WebP '+name);
    const image=sharp(bytes),meta=await image.metadata();
    assert.deepEqual([meta.format,meta.width,meta.height,meta.channels],['webp',r.width,r.height,3],name);
    if(subject){
      const {rect}=targets.views[subject].find(v=>v.factor===factor);
      assert.deepEqual(r.rect,rect,'Moved rectangle '+name);
      assert.deepEqual([r.width,r.height],[rect[2]*factor,rect[3]*factor],name);
      assert(Number.isFinite(r.maxErrorPx)&&r.maxErrorPx>=0&&r.maxErrorPx<.003,'Registration error '+name);
      assert.equal(bytes.toString('ascii',12,16),'VP8L','Expected lossless WebP '+name);
      assert.equal(hash(await image.raw().toBuffer()),r.rgbSHA256,'Changed RGB '+name);
    }else assert.deepEqual([r.width,r.height],[1664,936],name);
    files[name]=bytes;
  }
  // Pin source, geometry and every named digest together, independently of live builders.
  assert.equal(hash(JSON.stringify(index)),receipt,'Changed 28 December desk receipt');
  return files;
}

async function room(bytes){
  const [window,,,,right]=await sample(bytes);
  // The left page is outside the trial meter's five patches. Use its sRGB transfer.
  const data=await sharp(bytes).removeAlpha().toColourspace('srgb').raw().toBuffer();
  const linear=x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4;
  let sum=0;
  for(let y=684;y<684+48;y++)for(let x=995;x<995+96;x++){
    const i=3*(y*1664+x);
    sum+=.2126*linear(data[i]/255)+.7152*linear(data[i+1]/255)+.0722*linear(data[i+2]/255);
  }
  return {right,left:+(100*sum/(96*48)).toFixed(4),window};
}

async function measure(off,on,bulb){
  const {data,info}=await sharp(bulb).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[1584,1188,3],'Expected the 18× lamp view');
  // Display Y′ on 0–255, centred on the same spot as fitting-meter.cjs --night.
  function centre(x0,y0,w,h){
    let sum=0,atLeast254=0;
    for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){
      const i=3*(y*info.width+x),v=.2126*data[i]+.7152*data[i+1]+.0722*data[i+2];
      sum+=v;
      if(v>=254)atLeast254++;
    }
    return {box:[x0,y0,w,h],meanY:+(sum/(w*h)).toFixed(4),atLeast254,pixels:w*h};
  }
  return {off:await room(off),on:await room(on),bulb:centre(839,987,120,90),fitting:centre(845,982,108,100)};
}

// Encoded display Y′ at the full room camera. Keep the two measurements
// separate from the linearized page and window values in measure().
async function appearance(off,on){
  const width=1664,height=936;
  const boxes={
    lantern:[160,389,9,13],shelf:[806,482,12,13],
    bulb:[1417,410,21,10],enamel:[1392,406,6,6],shade:[1356,392,157,53],
    below:[1428,440,21,12],farther:[1428,468,21,12],
    rightPage:[1248,680,96,48],leftPage:[995,684,96,48],sky:[1496,34,96,48]
  };
  async function decode(bytes,label){
    const invalid=label+' must be a readable single-frame PNG or WebP';
    assert(Buffer.isBuffer(bytes)&&bytes.length,invalid);
    const image=sharp(bytes);
    const meta=await image.metadata().catch(()=>{throw Error(invalid);});
    assert(['png','webp'].includes(meta.format)&&(meta.pages??1)===1,invalid);
    assert(meta.width===width&&meta.height===height,label+' must be a 1664 × 936 full room');
    return image.removeAlpha().toColourspace('srgb').raw().toBuffer().catch(()=>{throw Error(invalid);});
  }
  const dark=await decode(off,'OFF'),lit=await decode(on,'ON');
  function patch(data,[x,y,w,h]){
    let sum=0,peak=0,y254=0;
    for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){
      const k=3*(j*width+i),v=.2126*data[k]+.7152*data[k+1]+.0722*data[k+2];
      sum+=v;
      peak=Math.max(peak,v);
      if(v>=254)y254++;
    }
    return {mean:sum/(w*h),peak,y254};
  }
  const round=v=>+v.toFixed(2);
  const pair=(a,b)=>({off:round(a),on:round(b),change:round(b-a)});
  const native={};
  for(const [name,box] of Object.entries(boxes)){
    const a=patch(dark,box),b=patch(lit,box);
    native[name]={box,...pair(a.mean,b.mean),peak:round(b.peak),y254:b.y254,pixels:box[2]*box[3]};
  }
  function ink(markBox,...paperBoxes){
    const gap=data=>paperBoxes.reduce((s,b)=>s+patch(data,b).mean,0)/paperBoxes.length-patch(data,markBox).mean;
    return {markBox,paperBoxes,...pair(gap(dark),gap(lit))};
  }
  return {width,height,native,ink:{
    left:ink([991,709,2,8],[981,709,5,8]),
    right:ink([1228,671,6,4],[1228,660,6,4],[1228,682,6,4])
  }};
}

async function check(){
  const files=await images(JSON.parse(read('proofs/desk-review.json')));
  history(JSON.parse(read('reviews.json')));
  const payload=read('data.js').match(/globalThis\.StarGlassData=(\{[\s\S]*\});\s*$/);
  assert(payload,'Missing offline register');
  history(JSON.parse(payload[1]).reviews);
  const lines=read('README.md').split(/\r?\n/);
  for(const [name,,,,event] of views){
    if(event)assert(lines.some(s=>s.includes('2026-12-28 · '+event)&&s.includes('](proofs/'+name+')')),
      'Missing register history link for '+event);
  }
  const notes=read('../../workstreams/OBSERVATORY.md').split('## Room review · 28 December 2026')[1]?.split('\n## ')[0];
  for(const name of [...Object.keys(files),'desk-review.json'])
    assert(notes?.includes('](../scenes/inventory/proofs/'+name+')'),'Missing room review link '+name);
  const result=await measure(files['desk-dark.webp'],files['desk-light.webp'],files['lamp-bulb-18.webp']);
  const {off,on,bulb,fitting}=result;
  const paragraph=notes.split(/\r?\n/).find(line=>line.includes('right page')&&line.includes('left page'));
  assert(paragraph?.includes('96 × 48')&&paragraph.includes('(1248, 680)')&&paragraph.includes('(995, 684)'),
    'Missing page patch dimensions or positions');
  assert.deepEqual(paragraph.match(/\d+\.\d+/g)?.slice(0,5),[off.right,on.right,off.left,on.left,off.window].map(v=>v.toFixed(2)),
    'Midnight measurements differ from the review');
  assert.equal(on.window.toFixed(2),off.window.toFixed(2),'Window differs from the review');
  for(const box of [bulb,fitting])assert.equal(box.atLeast254,10800,'Unexpected bulb reading');
  return result;
}

async function run(args){
  if(!args.length)return check();
  if(args[0]==='--appearance'){
    assert.equal(args.length,3,'Use --appearance OFF ON');
    return appearance(fs.readFileSync(args[1]),fs.readFileSync(args[2]));
  }
  assert(args.length===4&&args[0]==='--measure','Use --measure OFF.webp ON.webp BULB.webp');
  return measure(...args.slice(1).map(file=>fs.readFileSync(file)));
}
if(require.main===module)run(process.argv.slice(2)).then(result=>console.log(JSON.stringify(result,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={check,measure,images,history,appearance};
