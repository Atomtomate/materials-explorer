'use strict';
// Four surface patches in straight plan view. A coloured cell is one site.
// Keep its jittered location inside the cell and do not infer missing sites.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {digest}=require('./layers.cjs');
const series=[['Dawn','dawn-121-47-13-814'],['Day','day-121-47-13-814'],
  ['Night','night-89-41-7-814'],['Repeat','dawn-133-59-17-2767']];
const turns=['Straight','Refracted'];
const read=(dir,f)=>JSON.parse(fs.readFileSync(path.join(dir,f+'.json'),'utf8'));
const footprint=(root)=>{
  const gate=read(root,'model-7c/dawn');
  assert.equal(gate.fit.water,'turned');
  const q=gate.parts.gardens.shelf;
  assert.equal(q.skew,-1.02);
  assert.deepEqual(q.stairs.map(x=>x[1]),[.14,.35,.61,.93]);
  return {gate,q};
};
function open(dir,record,filename) {
  const values=fs.readFileSync(path.join(dir,filename+'.npy'));
  const [nx,ny]=record.grid;
  assert.equal(values[0],147);
  assert.equal(values.subarray(1,6).toString(),'NUMPY');
  assert.equal(values.readUInt16LE(6),1);
  const pos=10+values.readUInt16LE(8),description=values.subarray(10,pos).toString();
  assert(description.includes("'descr': '<u2'")&&description.includes("'fortran_order': False"));
  assert(description.includes("'shape': (4, "+ny+', '+nx+', 4)'));
  assert.equal(values.length-pos,2*4*ny*nx*4);
  const grid=new Uint16Array(values.buffer,values.byteOffset+pos,(values.length-pos)/2);
  assert.deepEqual(record.states,['both','onlySnell','onlyStraight','neither']);
  for(const [j,l] of record.levels.entries()){
    const total=[0,0,0,0];
    for(let i=0;i<ny*nx;i++){
      const index=(j*ny*nx+i)*4;
      let s=0;
      for(let k=0;k<4;k++){
        total[k]+=grid[index+k];
        s+=grid[index+k];
      }
      assert(s===0||s===record.samples);
    }
    assert.deepEqual(total,record.states.map(k=>l.streams[k]||0));
    assert.equal(total.reduce((x,y)=>x+y),l.rays);
    assert.equal(Object.values(l.sites).reduce((x,y)=>x+y)*record.samples,l.rays);
    assert.equal(Object.values(l.straightBlocked).reduce((x,y)=>x+y),total[1]+total[3]);
    assert.equal(Object.values(l.refractedBlocked).reduce((x,y)=>x+y),total[2]+total[3]);
  }
  return {grid,raw:digest(values),meta:digest(fs.readFileSync(path.join(dir,filename+'.json')))};
}
function stats(rec,bent) {
  return rec.levels.map(k=>{
    const n=k.rays,visible=k.streams.both+(k.streams[bent?'onlySnell':'onlyStraight']||0);
    const rate=visible/n;
    return {visible,n,rate,label:(rate*100).toFixed(2)+'%'};
  });
}
function checks(root) {
  const {gate,q}=footprint(root),dir=path.join(root,'steps-1');
  const rows=series.map(([name,file])=>{
    const rec=read(dir,file),v=open(dir,rec,file);
    for(const k of ['fit','craft','fittings'])assert.deepEqual(rec[k],gate[k]);
    for(const [k,hash] of Object.entries(rec.source)){
      if(!['bench/paths.py','bench/solar.py'].includes(k))assert.equal(hash,gate.source[k],k);
    }
    assert.deepEqual(rec.levels.map(l=>l.depth),q.stairs.map(k=>k[1]));
    return {name,file,rec,...v};
  });
  assert.deepEqual(rows[0].rec.natural,rows[3].rec.natural);
  assert.notEqual(rows[0].rec.seed,rows[3].rec.seed);
  return {q,rows,dir};
}
const ramp=['#2f5972','#396478','#416c7b','#4a7b80','#64878a','#88978b','#aba48a',
            '#c3ae81','#dfb76d','#f6c361','#ffd279','#ffdf94','#ffe4a8','#fff0ca'];
const water='#0c1f2c',white='#eff7f8',aqua='#90c4d6',gold='#ffd082';
function chart({name,rec,grid},q,bent) {
  const a=rec.natural.elevation,limb=rec.natural.source.includes('Sun')?'Sun':'Moon';
  const [nx,ny]=rec.grid,n=rec.samples;
  const scale=172,W=1552,H=928;
  const xml=['<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'" font-family="Segoe UI,Arial" fill="'+white+'">'];
  const line=(x,y,r,s,c,w=1.5,extra='')=>xml.push(`<path d="M${x} ${y} L${r} ${s}" fill="none" stroke="${c}" stroke-width="${w}" ${extra}/>`);
  const box=(x,y,w,h,c,rx=0)=>xml.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${c}"/>`);
  const text=(x,y,t,c=white,size=25,extra='')=>xml.push(`<text x="${x}" y="${y}" fill="${c}" font-size="${size}" ${extra}>${t}</text>`);
  const pt=(x,y)=>[275+(x-.9)*scale,902-(y-2.36)*scale];
  box(0,0,W,H,water);
  // One-metre grid for the footprint. Increasing Y is towards open sea.
  for(let k=1;k<=5;k++){
    const [x]=pt(k,0);
    line(x,52,x,885,'#1b384a',1);
  }
  for(let k=3;k<=7;k++){
    const [,y]=pt(0,k);
    line(265,y,1000,y,'#1b384a',1);
  }
  const numbers=stats(rec,bent);
  for(const [j,[edge,depth]] of q.stairs.entries()){
    const [x0,x1]=q.ends[j],span=q.back[j]-edge;
    const point=(u,v)=>{
      const x=x0+(x1-x0)*u;
      return pt(x,edge+q.skew*(x-.9)+span*v);
    };
    const layers=Array.from({length:ramp.length+1},()=>[]);
    for(let v=0;v<ny;v++)for(let u=0;u<nx;u++){
      const i=((j*ny+v)*nx+u)*4;
      const hit=grid[i]+grid[i+(bent?1:2)];
      const total=grid[i]+grid[i+1]+grid[i+2]+grid[i+3];
      const k=total?Math.round(hit*(ramp.length-1)/total):ramp.length;
      const corners=[[u,v],[u+1,v],[u+1,v+1],[u,v+1]].map(([x,y])=>point(x/nx,y/ny).map(i=>i.toFixed(2)).join(','));
      layers[k].push('M'+corners.join('L')+'Z');
    }
    for(const [k,parts] of layers.entries())if(parts.length){
      const fg=ramp[k]||'#0c1f2c';
      xml.push('<path fill="'+fg+'" stroke="'+fg+'" stroke-width=".34" d="'+parts.join('')+'"/>');
    }
    xml.push('<path d="M'+[point(0,0),point(1,0),point(1,1),point(0,1)].join('L')+'Z" fill="none" stroke="#90b4c3" stroke-width="1.7"/>');
    const [x,y]=point(0,.5);
    // Pair each depth with its lip. A leader across the adjoining step
    // would hide some of the actual observations.
    const ty=165+171*j;
    function badge(cx,cy){
      xml.push(`<circle cx="${cx}" cy="${cy}" r="19" fill="${water}" stroke="${gold}" stroke-width="1.7"/>`);
      text(cx,cy+8,String(j+1),gold,23,'font-weight="600" text-anchor="middle"');
    }
    line(x-19,y,x,y,gold,2);
    badge(x-37,y);badge(68,ty-25);
    text(102,ty-15,(depth*100).toFixed(0)+' cm',aqua,27);
    text(47,ty+34,numbers[j].label,gold,37,'font-weight="600"');
  }
  text(48,79,turns[+bent].toUpperCase(),aqua,20,'letter-spacing="2.4"');
  line(57,833,57+scale,833,white,3);
  for(const x of [57,57+scale])line(x,825,x,841,white,3);
  text(57,877,'1 metre',aqua,24);
  line(1023,64,1023,871,'#315269',1.8);
  text(1073,98,name.toUpperCase()+'    /    '+limb+'  '+a+'°',aqua,24,'letter-spacing="1.6"');
  text(1071,165,turns[+bent]+' path',white,46,'font-family="Georgia"');
  text(1073,219,'Share of directions clear',white,26);
  for(const [j,c] of ramp.entries())box(1073+29*j,246,29,25,c);
  text(1072,307,'0%',aqua,22);
  text(1479,307,'100%',aqua,22,'text-anchor="end"');
  text(1073,351,'Gaps mark omitted cells.',aqua,23);
  line(1073,392,1488,392,'#315269');
  text(1073,452,'Second step',white,31,'font-family="Georgia"');
  text(1073,495,'Ideal ray with no obstacle',aqua,23);
  const x=1105,y=657,d=.35,f=131,e=a*Math.PI/180;
  const travel=d/(bent?Math.sqrt(1-(Math.cos(e)/1.333)**2):Math.sin(e));
  const cross=x+f*Math.sqrt(travel*travel-d*d);
  const length=Math.min((1485-cross)/Math.cos(e),118/Math.sin(e));
  const top=cross+Math.cos(e)*length,start=y-Math.sin(e)*length;
  box(1073,y,413,97,'#153f53',3);
  line(1073,y,1486,y,'#93cbe1',2);
  line(cross,547,cross,y+96,'#78a3b8',1.5,'stroke-dasharray="5 6"');
  line(top,start,cross,y,gold,4.5);
  line(cross,y,x,y+d*f,gold,4.5);
  line(x-19,y+d*f,x+29,y+d*f,white,5);
  xml.push(`<circle cx="${cross}" cy="${y}" r="6" fill="${gold}"/>`);
  text(1073,820,travel.toFixed(2)+' m',gold,34,'font-weight="600"');
  text(1073,864,'under water',white,24);
  return Buffer.from(xml.join('')+'</svg>');
}
async function bake(root){
  const {q,rows,dir}=checks(root);
  const manifest=[];
  for(const row of rows)for(const bent of [false,true]){
    const target=row.file+'-'+turns[+bent].toLowerCase();
    const svg=chart(row,q,bent);
    const plate=await sharp(svg).png().toBuffer();
    fs.writeFileSync(path.join(dir,target+'.png'),plate);
    const group={file:target,input:row.file,meta:row.meta,raw:row.raw,sha:digest(plate),stats:stats(row.rec,bent)};
    manifest.push(group);
    console.log(target,group.stats.map(k=>k.label).join('  '));
  }
  fs.writeFileSync(path.join(dir,'traces.json'),JSON.stringify(manifest,null,2)+'\n');
}
module.exports={bake,checks,stats,turns,series};
if(require.main===module)bake(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});
