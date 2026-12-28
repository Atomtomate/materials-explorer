'use strict';
// Reproject all strips in world space after the XY translation.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {read}=require('../../trial/surfaces.cjs');
const {dock}=require('./approach.cjs');
const hash=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const grid=require('./assembly/aligned/approach.json');
const smalt=require('./assembly/smalt/meter.json')['day-smalt'];
const folder=path.join(__dirname,'assembly','aligned');
const root=path.resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/water');
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const median=a=>{const b=[...a].sort((a,b)=>a-b);return (b[(a.length-1)>>1]+b[a.length>>1])/2;};
const C=(a,b)=>(a-b)/(a+b);
const round=(_,v)=>typeof v==='number'?Number(v.toPrecision(7)):v;
const Y=(r,g,b)=>.2126*r+.7152*g+.0722*b;
const rgb=f=>[0,1,2].map(f);

function stats(a){
  let run=0,best=0;
  for(const z of a){run=z>.05?run+1:0;best=Math.max(run,best);}
  return {median:median(a),positive:a.filter(z=>z>0).length,
    above05:a.filter(z=>z>.05).length,longest05:best,values:a};
}

async function frame(mode){
  const tag='day-'+mode;
  const dir=path.join(root,mode);
  const at=ext=>path.join(dir,tag+ext);
  const rec=JSON.parse(fs.readFileSync(at('.json'),'utf8'));
  const r=mode==='smalt'?grid.held:grid.candidate;
  const {dx,dy}=r;
  for(const [name,sha] of Object.entries(rec.files))assert.equal(hash(path.join(dir,name)),sha);
  if(mode==='smalt')assert.deepEqual(rec.files,smalt.files);
  else{
    assert.equal(rec.placement.dx,dx);assert.equal(rec.placement.dy,dy);
    assert.deepEqual(rec.control,smalt.files);
    for(const [name,sha] of Object.entries(rec.placementSource))
      assert.equal(hash(path.join(__dirname,name)),sha);
  }
  const [x0,y0,x1,y1]=rec.clip,w=x1-x0,h=y1-y0;
  const buf=await sharp(at('.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
  const get=key=>{
    const f=read(at(key+'.exr'),w,h);
    return rgb(c=>f['Linear.'+'RGB'[c]]);
  };
  const full=get('');
  const col=get('-GlossCol'),direct=get('-GlossDir'),indirect=get('-GlossInd');
  const raw=Float64Array.from(full[0],(r,i)=>Y(r,full[1][i],full[2][i]));
  const display=Float64Array.from(raw,(_,i)=>Y(buf[3*i],buf[3*i+1],buf[3*i+2]));
  const gloss=Float64Array.from(raw,(_,i)=>Y(...rgb(c=>col[c][i]*(direct[c][i]+indirect[c][i]))));
  const map=rec.variant.stairs.map(([q,d],j)=>{
    const row=new Map();
    for(let x=x0;x<x1;x++){
      function project(offset,depth){
        const pos=X=>dock(X+dx,q+rec.variant.skew*(X-.9)+offset+dy,depth);
        let [a,b]=rec.variant.ends[j];
        const u=x+.5;
        if(pos(a).u>u||pos(b).u<u)return null;
        for(let i=0;i<34;i++){const m=(a+b)*.5;if(pos(m).u<u)a=m;else b=m;}
        return pos(a);
      }
      const top=project(.52,d),face=project(.003,(d+rec.variant.depthBelow[j])*.5),tile=project(.123,d-.008);
      if(![top,face,tile].every(p=>p&&p.ok&&p.v>=y0+2))continue;
      row.set(x,{top:Math.floor(top.v),face:Math.floor(face.v),tile:Math.floor(tile.v)});
    }
    return row;
  });
  const sample=(data,j,key,xs,shift=0)=>{
    let sum=0;
    for(const x of xs){
      const y=map[j].get(x)[key]+shift;
      assert(y>y0&&y<y1-1);
      const i=(y-y0)*w+x-x0;
      sum+=data[i-w]+data[i]+data[i+w];
    }
    return sum/(3*xs.length);
  };
  const common=[...map[0].keys()].filter(x=>map.every(r=>r.has(x)));
  const start=758;
  const n=Math.floor((common.at(-1)-start+1)/18);
  const spans=map.map((r,j)=>{
    const xs=Array.from(r.keys());
    const row={x:[xs[0],xs.at(-1)],n:xs.length};
    for(const [key,data] of Object.entries({raw,display})){
      const F=sample(data,j,'face',xs),T=sample(data,j,'top',xs),M=sample(data,j,'tile',xs);
      row[key]={face:F,top:T,tile:M,contrast:C(T,F),rim:C(T,M)};
    }
    row.glossShare=sample(gloss,j,'face',xs)/row.raw.face;
    return row;
  });
  function check(data,count,shift){
    const pairs=[[],[],[]],all=[],local=[[],[],[],[]];
    for(let i=0;i<count;i++){
      const xs=Array.from({length:18},(_,a)=>start+18*i+a);
      const T=map.map((_,j)=>sample(data,j,'top',xs,shift));
      const F=map.map((_,j)=>sample(data,j,'face',xs,shift));
      for(let j=0;j<4;j++)local[j].push(C(T[j],F[j]));
      for(let j=0;j<3;j++)pairs[j].push(Math.min(C(T[j+1],F[j]),C(T[j+1],F[j+1])));
      all.push(Math.min(...pairs.map(a=>a[i])));
    }
    return {pair:pairs.map(stats),all:stats(all),local:local.map(stats)};
  }
  assert(n>=8);
  const summary={dx,dy,spans,files:rec.files,image:smalt.image,placement:rec.placement,
    source:rec.placementSource,seed:rec.seed,device:rec.device,samples:rec.samples,
    prefilter:[common[0],common.at(-1)],columns:common.length,wholeBlocks:n};
  for(const [key,data] of Object.entries({raw,display})){
    summary[key]=check(data,8,0);
    summary[key].nudge=[-1,1].map(s=>check(data,8,s).all.above05);
    summary[key].available=check(data,n,0).all;
    if(mode==='smalt'){
      for(let i=0;i<8;i++)assert(Math.abs(summary[key].all.values[i]-smalt[key].worstByBlock[i])<1.e-6,
        JSON.stringify([key,summary[key].all.values,smalt[key].worstByBlock]));
    }
  }
  if(mode==='approach'&&process.argv.includes('--save')){
    const name=path.join(folder,tag+'.webp');
    await sharp(at('.png')).webp({quality:97,smartSubsample:true}).toFile(name);
    summary.image=hash(name);
  }
  console.log(mode,JSON.stringify([summary.prefilter,n,spans.map(s=>[s.n,s.display.contrast,s.display.rim,s.glossShare]),
    ...[summary.raw,summary.display].map(r=>[r.pair.map(p=>p.above05),r.all,r.nudge,r.available.above05])],round));
  return {summary,rec};
}

async function main(){
  const held=await frame('smalt');
  if(process.argv.includes('--base'))return;
  const moved=await frame('approach');
  for(const key of ['lights','natural','seed','samples','exposure','device','version','source','alignment',
                       'variant','camera','mood','view','size','clip','change','code'])
    assert.deepEqual(held.rec[key],moved.rec[key],key);
  if(process.argv.includes('--save'))fs.writeFileSync(path.join(folder,'approach-meter.json'),
    JSON.stringify({held:held.summary,moved:moved.summary},round,2)+'\n');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
