'use strict';
// A daylight legibility check using the same projected strips on both treatments.
// Raw = linear before denoising. Display = code values after the print transform.
const {read}=require('../../trial/surfaces.cjs');
const {project}=require('./turn_meter.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const hash=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const folder=path.join(__dirname,'assembly','smalt');
const root=path.resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/water');
const held=require('./assembly/aligned/turned.json');
const proof=require('./assembly/aligned/sightlines.json');
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const median=a=>{const b=[...a].sort((a,b)=>a-b);return (b[(a.length-1)>>1]+b[a.length>>1])/2;};
const contrast=(a,b)=>(a-b)/(a+b);
const round=(_,v)=>typeof v==='number'?Number(v.toPrecision(6)):v;
const Y=(r,g,b)=>.2126*r+.7152*g+.0722*b;
const rgb=f=>[0,1,2].map(f);

function stats(a){
  let run=0,best=0;
  for(const z of a){run=z>.05?run+1:0;best=Math.max(run,best);}
  return {median:median(a),positive:a.filter(z=>z>0).length,
    above05:a.filter(z=>z>.05).length,longest05:best};
}

async function frame(id,save){
  const old=id.endsWith('-turned');
  const src=path.join(root,old?'aligned':'smalt');
  const at=ext=>path.join(src,id+ext);
  const rec=JSON.parse(fs.readFileSync(at('.json'),'utf8'));
  const close=rec.view==='shelf',ref=held[close?'shelf':'day'];
  assert.deepEqual(rec.alignment,proof.alignment);
  assert(!Object.values(rec.lights).some(Boolean));
  if(!old){
    assert.deepEqual(rec.control,ref.files);
    for(const [name,sha] of Object.entries(rec.code))assert.equal(hash(path.join(__dirname,name)),sha);
    assert.equal(rec.change.active,id.endsWith('-smalt'));
  }else assert.deepEqual(rec.files,ref.files);
  for(const [name,sha] of Object.entries(rec.files))assert.equal(hash(path.join(src,name)),sha);
  const [x0,y0,x1,y1]=rec.clip,w=x1-x0,h=y1-y0;
  const print=await sharp(at('.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
  assert.equal(print.length,w*h*3);
  const get=key=>{
    const f=read(at(key+'.exr'),w,h);
    return rgb(c=>f['Linear.'+'RGB'[c]]);
  };
  const full=get('');
  const planes={};
  if(rec.files[id+'-GlossCol.exr']){
    for(const k of ['Gloss','Trans']){
      const color=get('-'+k+'Col'),dir=get('-'+k+'Dir'),ind=get('-'+k+'Ind');
      planes[k]=rgb(c=>Float32Array.from(color[c],(v,i)=>v*(ind[c][i]+dir[c][i])));
    }
  }
  const raw=Float64Array.from(full[0],(r,i)=>Y(r,full[1][i],full[2][i]));
  const display=Float64Array.from(raw,(_,i)=>Y(print[i*3],print[i*3+1],print[i*3+2]));
  const lo=close?170:758,blocks=close?14:10;
  const hi=lo+18*blocks-1;
  const stair=rec.variant;
  const map=stair.stairs.map(([,d],j)=>{
    const row=new Map();
    for(let x=x0;x<x1;x++){
      function ypos(offset,depth){
        const pos=X=>project(rec,j,X,offset,depth);
        let [a,b]=stair.ends[j];
        const u=x+.5;
        if(pos(a)[0]>u||pos(b)[0]<u)return NaN;
        for(let i=0;i<32;i++){
          const mid=(a+b)*.5;
          if(pos(mid)[0]<u)a=mid;else b=mid;
        }
        return Math.floor(pos(a)[1]);
      }
      const top=ypos(.52,d),face=ypos(.003,(d+stair.depthBelow[j])*.5);
      const below=ypos(.003,stair.depthBelow[j])+4;
      if([face,top].every(y=>y>y0&&y<y1-1)) row.set(x,{top,face,below});
    }
    for(let x=lo;x<=hi;x++)assert(row.has(x),id+' column '+x+' row '+j);
    return row;
  });
  const samples=(j,key,xs,dy)=>{
    const ids=[];
    for(const x of xs){
      const y=map[j].get(x)[key]+dy;
      assert(y>y0&&y<y1-1,id+' '+j+' '+x+' '+y+' dy='+dy);
      for(let n=-1;n<=1;n++)ids.push((y+n-y0)*w+x-x0);
    }
    return ids;
  };
  const pick=(data,ids)=>mean(ids.map(i=>data[i]));
  const luma=(data,ids)=>Y(...rgb(c=>pick(data[c],ids)));
  function common(data,dy){
    const pairs=[[],[],[]],all=[],faces=[[],[],[],[]];
    for(let k=0;k<blocks;k++){
      const xs=Array.from({length:18},(_,a)=>lo+18*k+a);
      const F=map.map((_,j)=>pick(data,samples(j,'face',xs,dy)));
      const T=map.map((_,j)=>pick(data,samples(j,'top',xs,dy)));
      for(let j=0;j<4;j++)faces[j].push(contrast(T[j],F[j]));
      for(let j=0;j<3;j++)
        pairs[j].push(Math.min(contrast(T[j+1],F[j]),contrast(T[j+1],F[j+1])));
      all.push(Math.min(...pairs.map(a=>a[k])));
    }
    return {pair:pairs.map(stats),all:stats(all),worstByBlock:all,face:faces.map(stats)};
  }
  function fullSpan(j){
    const xs=Array.from(map[j].keys());
    const F=samples(j,'face',xs,0),T=samples(j,'top',xs,0);
    const frameStats={x:[xs[0],xs.at(-1)],columns:xs.length};
    for(const [key,data] of Object.entries({raw,display})){
      const face=pick(data,F),top=pick(data,T);
      frameStats[key]={face,top,contrast:contrast(top,face)};
    }
    const a=rgb(c=>pick(full[c],F));
    frameStats.blueFraction=a[2]/a.reduce((s,v)=>s+v);
    if(planes.Gloss){
      const gloss=luma(planes.Gloss,F),trans=luma(planes.Trans,F);
      frameStats.gloss=gloss;
      frameStats.trans=trans;
      frameStats.residual=frameStats.raw.face-gloss-trans;
      frameStats.glossShare=gloss/frameStats.raw.face;
    }
    if(j===3){
      const lower=xs.filter(x=>{const y=map[j].get(x).below;return y>y0&&y<y1-1;});
      const edge=samples(j,'face',lower,0),bed=samples(j,'below',lower,0);
      frameStats.below={x:[lower[0],lower.at(-1)],raw:contrast(pick(raw,bed),pick(raw,edge)),
        display:contrast(pick(display,bed),pick(display,edge))};
    }
    return frameStats;
  }
  const summary={files:rec.files,seed:rec.seed,device:rec.device,version:rec.version,samples:rec.samples,
    exposure:rec.exposure,clip:rec.clip,natural:rec.natural,lamps:rec.lights,change:rec.change,
    camera:rec.camera,runner:rec.runner,code:rec.code,commonX:[lo,hi],blocks,
    full:map.map((_,j)=>fullSpan(j))};
  for(const [k,v] of Object.entries({raw,display})){
    summary[k]=common(v,0);
    summary[k].nudge=[-1,1].map(dy=>common(v,dy).all.above05);
  }
  if(save&&!old){
    fs.mkdirSync(folder,{recursive:true});
    const file=path.join(folder,id+'.webp');
    await sharp(at('.png')).webp({quality:97,smartSubsample:true}).toFile(file);
    summary.image=hash(file);
  }else if(old)summary.image=ref.image;
  console.log(id,JSON.stringify([summary.full.map(v=>[v.columns,v.display.contrast,v.raw.face,v.glossShare,v.blueFraction]),
    ...[summary.raw,summary.display].map(r=>[r.pair.map(p=>p.above05),r.all,r.nudge]),summary.full[3].below],round));
  return {rec,summary};
}

async function main(){
  const requested=process.argv.slice(3).filter(a=>!a.startsWith('--'));
  const save=process.argv.includes('--save');
  const pairs=[['day-turned','day-smalt'],['shelf-turned','shelf-smalt'],['repeat-stone','repeat-smalt']];
  const result={},rows={};
  if(save)assert.equal(requested.length,0);
  for(const tag of (requested.length?requested:pairs.flat())){
    const {rec,summary}=await frame(tag,save);
    result[tag]=summary;rows[tag]=rec;
  }
  for(const [a,b] of pairs){
    if(!rows[a]||!rows[b])continue;
    for(const key of ['lights','natural','seed','samples','exposure','device','version','source','alignment',
                       'variant','camera','mood','view','size','clip'])
      assert.deepEqual(rows[a][key],rows[b][key],key);
    if(rows[a].change)for(const key of ['shape','tide','bed'])
      assert.deepEqual(rows[a].change[key],rows[b].change[key]);
  }
  if(save)fs.writeFileSync(path.join(folder,'meter.json'),JSON.stringify(result,round,2)+'\n');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
