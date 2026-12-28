'use strict';
// A second reader for bench/sunbed.py. Read the actual binary calculation.
// Only the five visual layers are compressed for the viewer.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {digest}=require('./layers.cjs');
const series={
  empty:'dawn-flat-2-609-13-clear',flat:'dawn-flat-2-609-13',
  dawn:'dawn-quiet-4-907-13',day:'day-quiet-4-907-13',night:'night-quiet-3-609-13',
  dawnCheck:'dawn-quiet-2-609-13',dayCheck:'day-quiet-2-609-13',higher:'dawn-quiet-2-845-22'
};
const names=['unobstructed','crests','sky','stone','red','green','blue'];
const stage=['Surface alone','Between waves','Through the gate','Past the stone','Through water'];
const notes=[
  ['Refraction and focusing','All eligible faces take light.','Check adjacent waves next.'],
  ['Clear of nearby crests','A higher wave can block','the approach to the surface.'],
  ['Air path clear','Piers, buoys and the frame','can cut off the direct light.'],
  ['Water path clear','Treads, leaves and pebbles','can intercept the bent ray.'],
  ['After extinction','Absorption and scattering','reduce the direct light.']
];
const NX=512,NY=640,N=NX*NY;
const origin=[.72,2.28],pitch=.00875;
const sum=arr=>arr.reduce((s,n)=>s+n,0);
const weights=c=>{
  const v=c.map((a,i)=>a*[.2126,.7152,.0722][i]);
  return v.map(t=>t/sum(v));
};
const prop=(v,n=1)=>(v*100).toFixed(n)+'%';
const xmlEscape=str=>str.replace(/&/g,'&amp;').replace(/</g,'&lt;');
function load(dir,file) {
  const b=fs.readFileSync(path.join(dir,file+'.json')),rec=JSON.parse(b);
  const a=fs.readFileSync(path.join(dir,file+'.npy')),raw=digest(a);
  assert.equal(raw,rec.map);
  assert.equal(a[0],147);
  assert.equal(a.subarray(1,6).toString(),'NUMPY');
  assert.equal(a.readUInt16LE(6),1);
  const pos=10+a.readUInt16LE(8),description=a.subarray(10,pos).toString();
  assert(description.includes("'descr': '<f4'")&&description.includes("'fortran_order': False"));
  assert(description.includes("'shape': (4, 7, 640, 512)"));
  assert.equal(a.length-pos,4*4*N*7);
  const v=new Float32Array(a.buffer,a.byteOffset+pos,(a.length-pos)/4);
  return {file,rec,raw,meta:digest(b),grid:v};
}
function verify(row,gate) {
  const {rec,grid}=row,{parts:{water:q}}=gate;
  assert.equal(q.skew,-1.02);
  assert.equal(rec.pitch,pitch);
  assert.deepEqual(rec.bands,names);
  assert.deepEqual(rec.coefficients,q.absorption_m_inv.map((v,i)=>v+q.scattering_m_inv[i]));
  assert(rec.maxPowerDifference<2e-8);
  assert.equal(rec.air.ambiguous,0);
  assert.equal(rec.water.hidden,0);
  if(!rec.empty) {
    for(const k of ['fit','fittings','craft','natural'])assert.deepEqual(rec[k],gate[k],k);
    for(const k of ['air','water'])assert.equal(rec.checks[k].disagree,0);
    for(const [k,h] of Object.entries(rec.source))if(!k.startsWith('bench/'))assert.equal(gate.source[k],h,k);
  }
  const weightsY=weights(rec.natural.colour);
  const ids=new Uint8Array(N),planes=stage.map(()=>new Float32Array(N));
  const tests=[];
  for(const [j,l] of rec.levels.entries()) {
    const [front,depth]=q.stairs[j], [start,end]=q.ends[j], back=q.back[j];
    assert.equal(l.depth,depth);
    let count=0,ySum=0;
    const total=names.map(()=>0),all=names.map(()=>0);
    let err=0,maxY=0;
    const edges=grid.subarray(j*7*N,(j+1)*7*N);
    const e=.052;
    for(let i=0;i<N;i++){
      const x=origin[0]+pitch*((i%NX)+.5),y=origin[1]+pitch*((i/NX|0)+.5);
      const u=y-q.skew*(x-.9);
      const interior=x>start+e&&x<end-e&&u>front+e&&u<back-e;
      const on=x>start&&x<end&&u>front&&u<back;
      let yVal=0,prev=Infinity;
      for(let k=0;k<7;k++){
        const a=edges[i+k*N];
        if(!(a>=0&&Number.isFinite(a)))throw Error('Non-finite or negative');
        if(a>prev)throw Error('Light increases across a passive stop');
        all[k]+=a;
        if(interior)total[k]+=a;
        if(k<4){
          prev=a;
          if(on)planes[k][i]=a;
        }else yVal+=weightsY[k-4]*a;
      }
      if(on) {
        assert.equal(ids[i],0);
        ids[i]=j+1;planes[4][i]=yVal;
      }
      if(!interior)continue;
      count++;
      ySum+=yVal;
      maxY=Math.max(maxY,yVal);
    }
    assert.equal(count,l.cells);
    for(const [k,v] of total.entries()){
      const mean=v/count,full=all[k]*pitch*pitch/l.nominalArea;
      err=Math.max(err,Math.abs(mean-l.means[names[k]]),Math.abs(full-l.energyByArea[k]));
    }
    err=Math.max(err,Math.abs(ySum/count-l.ratioY));
    assert(err<2e-7&&Math.abs(maxY-l.peakY)<2e-6,'Re-read the raw grid');
    const target=rec.analytic[j];
    if(rec.empty)assert(Math.abs(target.fresnel-total[0]/count)<.001&&l.maxMeanDifference<.001);
    tests.push({count,err,depth,means:[...total.slice(0,4).map(n=>n/count),ySum/count]});
  }
  return {...row,tests,q,ids,planes};
}
function convergence(a,b) {
  const stats=[];
  assert.deepEqual(a.rec.natural,b.rec.natural);
  assert.deepEqual(a.rec.harmonics,b.rec.harmonics);
  assert.notEqual(a.rec.seed,b.rec.seed);
  for(let j=0;j<4;j++) {
    let count=0,x=0,y=0,xx=0,xy=0,yy=0,ae=0;
    for(let i=0;i<N;i++){
      if(a.ids[i]!==j+1)continue;
      assert.equal(a.ids[i],b.ids[i]);
      const p=a.planes[4][i],q=b.planes[4][i];
      x+=p;y+=q;xx+=p*p;xy+=p*q;yy+=q*q;ae+=Math.abs(p-q);
      count++;
    }
    const r=(count*xy-x*y)/Math.sqrt((count*xx-x*x)*(count*yy-y*y));
    const delta=b.tests[j].means[4]-a.tests[j].means[4];
    stats.push({count,r,mae:ae/count,delta});
  }
  return stats;
}
const knots=[[0,11,30,45],[.012,19,51,74],[.068,30,95,119],[.16,42,134,148],
    [.32,109,175,169],[.56,213,201,138],[1,254,178,70],[1.6,255,225,129],[2.5,255,251,226]];
function rgb(f){
  for(let j=1;j<knots.length;j++){
    const a=knots[j-1],b=knots[j];
    if(f>b[0])continue;
    return a.slice(1).map((v,i)=>Math.round(v+(b[i+1]-v)*(f-a[0])/(b[0]-a[0])));
  }
  return [255,251,226];
}
function falseColour(row,k){
  const px=Buffer.alloc(N*4);
  for(let i=0;i<N;i++) {
    if(!row.ids[i])continue;
    const offset=((NY-1-(i/NX|0))*NX+i%NX)*4;
    const [r,g,b]=rgb(row.planes[k][i]);
    px[offset]=r;px[offset+1]=g;px[offset+2]=b;px[offset+3]=255;
  }
  return px;
}
const W=1536,H=976;
const dark='#0c1f2c',white='#eff7f8',aqua='#90c4d6',gold='#ffd082';
async function chart(row,k) {
  const {q,rec,tests}=row;
  const {elevation,azimuth}=rec.natural;
  const level=rec.hour.toUpperCase(),limb=rec.hour==='night'?'MOON':'SUN';
  const base=[],ink=[];
  let svg=base;
  const line=(x,y,r,s,c,w=1.5)=>svg.push('<path d="M'+x+' '+y+' L'+r+' '+s+'" stroke="'+c+'" stroke-width="'+w+'"/>');
  const box=(x,y,w,h,c)=>svg.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>');
  const text=(x,y,t,c=white,size=25,extra='')=>svg.push('<text x="'+x+'" y="'+y+'" fill="'+c+'" font-size="'+size+'" '+extra+'>'+xmlEscape(t)+'</text>');
  const wrap=items=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'" font-family="Segoe UI,Arial">'+items.join('')+'</svg>');
  const x0=228,y0=37,w=720,h=900,s=w/(pitch*NX);
  const pt=(x,y)=>[x0+(x-origin[0])*s,y0+h-(y-origin[1])*s];
  // Each image has the same plan orientation and the same nonlinear key.
  box(0,0,W,H,dark);
  for(let i=1;i<=5;i++){
    const [x]=pt(i,3);
    line(x,58,x,916,'#1b384a',1.2);
  }
  for(let i=3;i<=7;i++){
    const [,y]=pt(1,i);
    line(x0,y,948,y,'#1b384a',1.2);
  }
  svg=ink;
  const badge=(x,y,n)=>{
    svg.push('<circle cx="'+x+'" cy="'+y+'" r="18" stroke="'+gold+'" stroke-width="1.7" fill="'+dark+'"/>');
    text(x,y+8,String(n),gold,23,'font-weight="600" text-anchor="middle"');
  };
  text(43,82,'MEAN   /   Y₀',aqua,22,'letter-spacing="1.6"');
  for(const [j,entry] of tests.entries()){
    const [a,b]=q.ends[j],[f,d]=q.stairs[j],u=q.back[j];
    const xy=(x,v)=>pt(x,v+q.skew*(x-.9));
    const corners=[xy(a,f),xy(b,f),xy(b,u),xy(a,u)];
    svg.push('<path d="M'+corners.map(p=>p.join(',')).join('L')+'Z" fill="none" stroke="#90b4c3" stroke-width="1.65"/>');
    const [x,y]=xy(a,(u+f)/2);
    line(x-16,y,x,y,gold,2);badge(x-34,y,j+1);
    const cy=159+j*163;
    badge(61,cy-7,j+1);
    text(90,cy+1,Math.round(100*d)+' cm',aqua,26);
    text(39,cy+55,prop(entry.means[k]),gold,39,'font-weight="600"');
  }
  line(46,858,46+s,858,white,3);
  for(const x of [46,46+s])line(x,850,x,866,white,3);
  text(46,905,'1 metre',aqua,24);
  line(981,60,981,916,'#315269',1.6);
  text(1024,95,level+'    /    '+limb+'  '+elevation+'°',aqua,23,'letter-spacing="1.6"');
  text(1022,171,stage[k],white,48,'font-family="Georgia"');
  text(1025,226,notes[k][0],gold,26);
  text(1025,275,notes[k][1],aqua,25);
  text(1025,308,notes[k][2],aqua,25);
  line(1025,359,1486,359,'#315269');
  text(1025,421,'Direct light',white,35,'font-family="Georgia"');
  text(1025,469,'Share of light on open water',aqua,25);
  const stops=[0,.05,.1,.2,.4,.6,.8,1,1.5,2.5];
  for(let j=0;j<stops.length-1;j++){
    const a=stops[j],b=stops[j+1];
    for(let i=0;i<50;i++)box(1026+50*j+i,509,1,32,'rgb('+rgb(a+(b-a)*i/50).join(',')+')');
  }
  for(const j of [0,2,4,7,9]){
    const x=1026+50*j;
    line(x,544,x,553,aqua,1.7);
    text(x,583,stops[j]===2.5?'2.5+':String(stops[j]),white,23,
       j===0?'':j===9?'text-anchor="end"':'text-anchor="middle"');
  }
  text(1025,637,'Focusing can raise a patch',aqua,24);
  text(1025,670,'above the open-water mean.',aqua,24);
  line(1025,721,1486,721,'#315269');
  text(1025,784,'At the steps',white,33,'font-family="Georgia"');
  text(1025,830,'Measured '+Math.round(1000*rec.offset)+' mm above the tiles',aqua,24);
  text(1025,872,'Bearing '+azimuth+'°   /   '+(rec.profile==='flat'?'Flat surface':'Short ripples'),aqua,24);
  const grid=await sharp(falseColour(row,k),{raw:{width:NX,height:NY,channels:4}})
      .resize(w,h,{kernel:'linear'}).png().toBuffer();
  return sharp(wrap(base)).composite([{input:grid,left:x0,top:y0},{input:wrap(ink)}]).png().toBuffer();
}
async function bake(root,choice) {
  const dir=path.join(root,'sunbed-1');
  const label=choice||Object.keys(series),index={},held={};
  if(typeof label==='string')throw Error('Use an array of cases');
  for(const key of label){
    const row=load(dir,series[key]);
    const gate=JSON.parse(fs.readFileSync(path.join(root,'model-7c',row.rec.hour+'.json')));
    const job=verify(row,gate);
    const {rec,file,raw,meta,tests}=job;
    const plates={};
    for(const k of (['dawn','day','night'].includes(key)?[0,1,2,3,4]:key==='flat'?[4]:[])){
      const buffer=await chart(job,k);
      const name=file+'-'+(k===4?'total':names[k])+'.png';
      fs.writeFileSync(path.join(dir,name),buffer);
      plates[k]={name,sha:digest(buffer)};
    }
    const {ids,planes}=job;
    held[key]={rec,tests,ids,planes};
    index[key]={file,raw,meta,tests,plates};
    console.log(key,tests.map(t=>prop(t.means[4],2)).join('  '));
  }
  const pairs=[['dawn','dawnCheck'],['day','dayCheck'],['dawnCheck','higher']];
  const compare={};
  for(const [a,b] of pairs)if(held[a]&&held[b]){
    compare[b]=convergence(held[a],held[b]);
    console.log(a,b,compare[b].map(k=>k.r.toFixed(5)+' / '+k.delta.toFixed(5)).join('  '));
  }
  const record=choice?'partial':'direct';
  fs.writeFileSync(path.join(dir,record+'.json'),JSON.stringify({index,compare},null,2)+'\n');
}
module.exports={load,verify,convergence,chart,bake,series};
if(require.main===module)bake(process.argv[2],process.argv[3]?process.argv.slice(3):null)
  .catch(e=>{console.error(e);process.exitCode=1;});
