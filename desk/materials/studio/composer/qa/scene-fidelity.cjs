'use strict';
// node composer/qa/scene-fidelity.cjs [--control]
// Read-only Station 3A trial. Compare the ZIP masters to the untouched PNGs.
// --control measures each WebP against itself. Nothing is written to disk.
// The display rectangles are wider than the measured masks. "r" uses only
// the washer alignment. localMatch allows an extra translation in output px.
// Pointer angles are estimates clockwise from 12. One pixel at r=60 is ~1°.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const JSZip=require('jszip');
const sharp=require('sharp');
const dir=path.resolve(__dirname,'../../../../../output/nocturne');
assert(process.argv.length===2||process.argv.length===3&&process.argv[2]==='--control',
  'Use node composer/qa/scene-fidelity.cjs [--control]');
const control=process.argv.includes('--control');
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const round=n=>+n.toFixed(3);
const rad=Math.PI/180;
const crops={
  panel:[60,39,780,372],dial:[210,96,226,226],pointer:[304,143,80,84],
  lamp:[542,95,228,228],volume:[293,237,60,23],station:[206,329,234,48],signal:[568,329,177,48],
  numerals:[281,141,84,25]
};
// Coarse, hand-marked bounding boxes seed a local search on these two scenes.
// All coordinates are native pixels from the top left. Pixel centres are i+.5.
const hints={window:[316,322,898,429],platform:[366,338,774,372]};
async function pixels(bytes) {
  const {data,info:{width,height,channels}}=await sharp(bytes).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(channels,3);
  const gray=new Float32Array(width*height);
  for(let i=0;i<gray.length;i++)gray[i]=.2126*data[3*i]+.7152*data[3*i+1]+.0722*data[3*i+2];
  function light(u,v){
    const x=u-.5,y=v-.5,a=Math.floor(x),b=Math.floor(y),i=a+b*width,t=x-a,s=y-b;
    return (1-s)*((1-t)*gray[i]+t*gray[i+1])+s*((1-t)*gray[i+width]+t*gray[i+width+1]);
  }
  function rgb(x,y){
    const offset=3*(Math.floor(x)+width*Math.floor(y));
    return data.subarray(offset,offset+3);
  }
  return {width,height,light,rgb};
}
function box(rect,m) {
  const [x,y,w,h]=rect;
  return [x*m.sx+m.tx,y*m.sy+m.ty,w*m.sx,h*m.sy].map(Math.round);
}
function visit([x,y,w,h],fn){
  for(let v=y+.5;v<y+h;v++)for(let u=x+.5;u<x+w;u++)fn(u,v);
}

// Pearson's correlation of display luma. This tests spatial agreement and
// is insensitive to an overall linear change in contrast and brightness.
function template(a,rect,mask=()=>true) {
  const points=[];
  let sum=0,squares=0;
  visit(rect,(x,y)=>{
    if(!mask(x,y))return;
    const value=a.light(x,y);
    points.push(x,y,value);sum+=value;squares+=value*value;
  });
  const n=points.length/3,variance=n*squares-sum*sum;
  return (b,m,dx=0,dy=0)=>{
    let sy=0,syy=0,sxy=0;
    for(let i=0;i<points.length;i+=3){
      const value=b.light(points[i]*m.sx+m.tx+dx,points[i+1]*m.sy+m.ty+dy);
      sy+=value;syy+=value*value;sxy+=value*points[i+2];
    }
    return (n*sxy-sum*sy)/Math.sqrt(variance*(n*syy-sy*sy));
  };
}
function match(score,b,m) {
  let dx=0,dy=0,best=score(b,m);
  for(const [span,step] of [[6,1],[.75,.25]]) {
    const x=dx,y=dy;
    for(let i=-span;i<=span;i+=step)for(let j=-span;j<=span;j+=step){
      const trial=score(b,m,x+i,y+j);
      if(trial>best){best=trial;dx=x+i;dy=y+j}
    }
  }
  return {dx,dy,r:round(best)};
}
// Register on the four outer washers, excluding the screw slots. Fit separate
// horizontal and vertical scales for these nearly front-facing photographs.
// Dial, pointer, lamp and lettering do not contribute to this alignment.
function register(a,b,guess,mm){
  const [x,y,w,h]=guess,sx=w/crops.panel[2],sy=h/crops.panel[3];
  const m={sx,sy,tx:x-crops.panel[0]*sx,ty:y-crops.panel[1]*sy};
  const anchors=[];
  for(const j of [1,-1])for(const i of [-1,1]){
    const [u,v]=mm(62.37*i,23.29*j);
    const score=template(a,[u-19,v-19,38,38],(x,y)=>Math.hypot(x-u,y-v)>9);
    const {dx,dy,r}=match(score,b,m);
    anchors.push({u,v,x:u*sx+m.tx+dx,y:v*sy+m.ty+dy,r});
  }
  const avg=fn=>mean(anchors.map(fn));
  const ax=avg(p=>p.u),ay=avg(p=>p.v);
  const kx=avg(p=>(p.u-ax)*p.x)/avg(p=>(p.u-ax)**2);
  const ky=avg(p=>(p.v-ay)*p.y)/avg(p=>(p.v-ay)**2);
  const tx=avg(p=>p.x)-kx*ax,ty=avg(p=>p.y)-ky*ay;
  const rms=Math.sqrt(avg(p=>(p.u*kx+tx-p.x)**2+(p.v*ky+ty-p.y)**2));
  return {map:{sx:kx,sy:ky,tx,ty},washerR:anchors.map(p=>p.r),rmsPx:round(rms)};
}

// Display-referred colour only. Neither hue nor brightness establishes power.
function amber(image,m,distance) {
  const ring=[0,0,0],core=[];
  let n=0;
  visit(crops.lamp,(x,y)=>{
    const r=distance(x,y),u=x*m.sx+m.tx,v=y*m.sy+m.ty;
    if(r<12)core.push(image.light(u,v));
    if(r>=26&&r<=53){
      const rgb=image.rgb(u,v);
      for(let c=0;c<3;c++)ring[c]+=rgb[c];
      n++;
    }
  });
  const [r,g,b]=ring.map(channel=>channel/n);
  return {ringRGB:[r,g,b].map(Math.round),coreLuma:round(mean(core)),
    ringLuma:round(.2126*r+.7152*g+.0722*b),
    warmHueDeg:r>g&&g>b?round(60*(g-b)/(r-b)):null};
}

// Locate the strongest light spoke anywhere in the inner dial. Skip the jewel,
// graduations and counterweight. Average across the hand's bright centreline.
function hand(image,m,[x,y]){
  const rays=[];
  for(let j=0;j<1440;j++){
    const angle=j*.25-180,t=angle*rad;
    let light=0;
    for(let r=21;r<=62;r++)light+=image.light((x+r*Math.sin(t))*m.sx+m.tx,(y-r*Math.cos(t))*m.sy+m.ty);
    rays.push({angle,light:light/42});
  }
  const best=rays.reduce((a,b)=>a.light>b.light?a:b);
  const other=Math.max(...rays.filter(r=>Math.cos((r.angle-best.angle)*rad)<.96).map(r=>r.light));
  const peak=rays.filter(r=>Math.cos((r.angle-best.angle)*rad)>.975&&r.light>best.light*.55);
  const angle=mean(peak.map(r=>r.angle*r.light))/mean(peak.map(r=>r.light));
  return {degrees:round(angle),contrast:round(best.light-other)};
}

async function compare(zip,name){
  const master=JSON.parse(await zip.file(name+'.json').async('text'));
  const bytes=await zip.file(name+'.webp').async('nodebuffer');
  const a=await pixels(bytes);
  const b=control?a:await pixels(fs.readFileSync(path.join(dir,'scene-trial','ai-'+name+'.png')));
  const size=({width,height})=>({width,height});
  assert.deepEqual(size(a),{width:900,height:450});
  if(!control)assert.deepEqual(size(b),{width:1536,height:1024});
  const mm=(x,y)=>[a.width/2+x*a.width/master.camera.spanMm,a.height/2-y*a.width/master.camera.spanMm];
  const [,dial,lamp]=master.instances.map(i=>mm(...i.transform.translationMm));
  const registration=register(a,b,control?crops.panel:hints[name],mm),m=registration.map;
  assert(registration.washerR.every(r=>r>.65)&&registration.rmsPx<2,'Check the four panel landmarks');
  const dist=([u,v])=>(x,y)=>Math.hypot(x-u,y-v);
  const g=dist(dial),l=dist(lamp);
  // Text-only interiors avoid counting the tablet outlines as lettering.
  const tests={
    panel:[crops.panel,(x,y)=>Math.abs(x-450)+Math.abs(y-225)<521],
    dial:[crops.dial,(x,y)=>g(x,y)<81],
    pointer:[crops.pointer],lamp:[crops.lamp,(x,y)=>l(x,y)<63],
    volume:[[300,242,46,13]],station:[[249,339,148,25]],signal:[[612,339,88,25]],
    // Two small printed marks (40 and 60), excluding the surrounding ticks.
    // Correlation compares shape and placement. It does not read the glyphs.
    numerals:[[289,149,68,10],(x,y)=>x<302||x>344]
  };
  const regions={};
  for(const [key,[rect,mask]] of Object.entries(tests)){
    const score=template(a,rect,mask);
    const result={source:crops[key],output:box(crops[key],m),r:round(score(b,m))};
    if(key!=='panel')result.localMatch=match(score,b,m);
    regions[key]=result;
  }
  // Exact RGB equality is intentionally strict. Count nearest samples without
  // interpolation. A rescaled but otherwise unchanged panel can differ too.
  let exact=0,total=0,error=0;
  visit(crops.panel,(x,y)=>{
    if(!tests.panel[1](x,y))return;
    const left=a.rgb(x,y),right=b.rgb(x*m.sx+m.tx,y*m.sy+m.ty);
    if(left.equals(right))exact++;
    for(let c=0;c<3;c++)error+=Math.abs(left[c]-right[c]);
    total++;
  });
  const shift=regions.dial.localMatch;
  const identity={sx:1,sy:1,tx:0,ty:0};
  const source=hand(a,identity,dial);
  const output=hand(b,{...m,tx:m.tx+shift.dx,ty:m.ty+shift.dy},dial);
  const optic={source:amber(a,identity,l),output:amber(b,m,l)};
  const authored=2.7*master.values['gauge.reading']-135;
  assert(Math.abs(source.degrees-authored)<1&&source.contrast>50);
  if(control){
    assert.equal(exact,total);
    assert.deepEqual(output,source);
    assert.deepEqual(optic.output,optic.source);
    for(const r of Object.values(regions)){assert.equal(r.r,1);assert.deepEqual(r.source,r.output)}
  }
  return {source:size(a),output:size(b),registration,regions,optic,
    panelRGB:{match:exact===total?'exact samples':'approximation',exact,total,meanAbsoluteError:round(error/(3*total))},
    pointer:{authored,source,output,deltaDegrees:round(output.degrees-source.degrees)}};
}

(async()=>{
  const zip=await JSZip.loadAsync(await require('../handoff.cjs').handoff(),{checkCRC32:true});
  const report={};
  for(const name of Object.keys(hints))report[name]=await compare(zip,name);
  console.log(JSON.stringify(report,null,2));
})().catch(err=>{console.error(err);process.exitCode=1});
