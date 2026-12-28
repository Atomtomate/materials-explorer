/* Measure the same physical aperture and camera rays in crossed analyser
   crops. A mask chooses an area. It does not claim individual water rays
   still land on the nominal flat-water surface under the waves. */
'use strict';
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {load,stats}=require('./mosaic.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const sub=(x,b)=>x.map((v,i)=>v-b[i]);
const norm=x=>x.map(v=>v/Math.hypot(...x));
const compact=values=>{
  const {mean,mid,p05,p95,p99,min,max,sd}=stats(values);
  return {mean,mid,p05,p95,p99,min,max,sd};
};
function held(frames){
  const first=frames[0].rec;
  const biases={neutral:0,up:1,right:-1,partial:.5};
  for(const {name,rec} of frames){
    for(const k of ['version','device','mood','size','exposure','samples','natural','camera','volumeBounces',
      'clampIndirect','lightgroups','lights','fit','fittings','craft','source','seed','fullSize','clip',
      'objects','materials','vertices','faces','view'])assert.deepEqual(rec[k],first[k],k);
    assert.deepEqual(Object.keys(rec.parts),Object.keys(first.parts));
    for(const key of Object.keys(first.parts)){
      if(key!=='analyser')assert.deepEqual(rec.parts[key],first.parts[key],key);
      else {
        const {setting,bias,...rest}=rec.parts[key];
        assert.equal(setting,name.split('-').at(-1));
        assert.equal(bias,biases[setting]);
        assert.deepEqual({...rest,setting:'neutral',bias:0},first.parts.analyser);
      }
    }
  }
  assert.deepEqual(frames.map(f=>f.rec.parts.analyser.setting).slice(0,3),['neutral','up','right']);
  assert.equal(first.view,'inlet');
  return first;
}
function masks(rec){
  const {camera:[eye,target,f],size:[w,h],parts:{water,gardens:{shelf}}}=rec;
  const [W,H]=rec.fullSize||rec.size,[left,top,right,bottom]=rec.clip||[0,0,W,H];
  assert.deepEqual([right-left,bottom-top],[w,h]);
  const {skew,stairs,ends,back}=shelf;
  assert.equal(ends.length,4);
  const F=norm(sub(target,eye)),R=norm([F[1],-F[0],0]),U=[R[1]*F[2],-R[0]*F[2],R[0]*F[1]-R[1]*F[0]];
  const [rx,ry]=rec.parts.port.rod;
  const rows=[];
  const make=(key,title,colour)=>{
    const row={key,title,colour,indices:[],angles:[]};
    rows.push(row);
    return row;
  };
  const tracks=stairs.map(([,d],j)=>[
    make('stone'+(j+1),'Stone '+(j+1),[255,216,112]),
    make('band'+(j+1),'Inlay '+(j+1),[59,116,252]),
    make('edge'+(j+1),'Face '+(j+1),[93,216,197])
  ]);
  const channel=make('reach','Open water',[225,109,208]),sun=make('glint','Glint corridor',[226,78,41]);
  const dock=make('dock','Oak',[191,247,143]),staff=make('rod','Staff',[191,247,143]);
  const used=new Uint8Array(w*h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const u=(x+left+.5)/W,t=(y+top+.5)/H,i=y*w+x;
    const d=norm(F.map((k,a)=>k+36/f*((u-.5)*R[a]+(.5-t)*H/W*U[a])));
    if(d[2]>=-.01)continue;
    const add=m=>{
      assert(!used[i]);
      m.indices.push(i);
      m.angles.push(Math.acos(-d[2])*180/Math.PI);
      used[i]=rows.indexOf(m)+1;
    };
    if(u>.499&&u<.55&&t>.962&&t<.994){add(dock);continue;}
    const ur=((rx-eye[0])*d[0]+(ry-eye[1])*d[1])/(d[0]*d[0]+d[1]*d[1]);
    const gap=Math.hypot(eye[0]+ur*d[0]-rx,eye[1]+ur*d[1]-ry);
    if(ur>0&&eye[2]+d[2]*ur>-.45&&gap<.149){
      if(gap<.034&&eye[2]+d[2]*ur>.21&&t>.637&&t<.78)add(staff);
      continue;
    }
    const sx=eye[0]-eye[2]*d[0]/d[2],sy=eye[1]-eye[2]*d[1]/d[2];
    const q=Math.sqrt(water.ior**2-d[0]**2-d[1]**2);
    const dx=d[0]/q,dy=d[1]/q,v0=sy-skew*(sx-.9),dv=dy-skew*dx;
    if(dv<=0)continue;
    const hit=[];
    for(const [j,[edge,dep]] of stairs.entries()){
      const [a,b]=ends[j],xt=sx+dep*dx,vt=v0+dep*dv,lower=water.depthBelow[j];
      if(xt>=a&&xt<=b&&vt>=edge&&vt<=back[j]){
        const margin=xt>a+.19&&xt<b-.16&&Math.hypot(xt-rx,sy+dep*dy-ry)>.248;
        const stone=vt>edge+.467&&vt<back[j]-.125;
        const band=vt>edge+.07&&vt<edge+.39;
        hit.push([dep,margin&&(stone||band)?tracks[j][band?1:0]:null]);
      }
      const z=(edge-v0)/dv,xf=sx+z*dx;
      if(xf>=a&&xf<=b&&z>dep&&z<=lower){
        const face=z>dep+.032&&z<lower-.032&&xf>a+.18&&xf<b-.13;
        hit.push([z,face?tracks[j][2]:null]);
      }
    }
    hit.sort((a,b)=>a[0]-b[0]);
    if(hit.length){if(hit[0][1])add(hit[0][1]);continue;}
    if(u>.697&&u<.739&&t>.672&&t<.712)add(channel);
    if(u>.851&&u<.879&&t>.693&&t<.747)add(sun);
  }
  for(const row of rows)assert(row.indices.length>40,row.key);
  return {rows,used};
}
function measure(m,frames){
  const axes=['neutral','up','right','partial'];
  const samples={};
  for(const key of ['pixels','display']){
    const series=frames.map(f=>m.indices.map(i=>f[key][i]));
    const [n,a,b,mid]=series;
    const diff=sub(a,b),error=n.map((x,i)=>.5*(a[i]+b[i])-x);
    samples[key]={
      values:Object.fromEntries(series.map((s,i)=>[axes[i],compact(s)])),
      crossed:compact(diff),crossedAbs:compact(diff.map(Math.abs)),
    };
    if(key==='pixels'){
      const abs=error.map(Math.abs);
      samples[key].meanRelativeError=mean(error)/mean(n);
      samples[key].error=compact(error);
      samples[key].absoluteError=compact(abs);
      if(mid)samples[key].partialError=compact(mid.map((x,i)=>x-.5*(a[i]+n[i])));
    }
  }
  return {key:m.key,title:m.title,n:m.indices.length,deg:compact(m.angles),...samples};
}
// Report the field result intact. Two extra slices ask if a few rare
// sparkles account for the difference between the crossed mean and neutral.
// All three settings share each selection. These slices are exploratory.
function sensitivity(rows,frames) {
  const {size:[w],fullSize:[W],clip:[left]}=frames[0].rec;
  const [whole,a,b]=frames.map(f=>f.pixels);
  function slice(ids){
    let n=0,x=0,y=0,z=0,abs=0;
    for(const i of ids){
      x+=whole[i];y+=a[i];z+=b[i];
      abs+=Math.abs(.5*(a[i]+b[i])-whole[i]);
      n++;
    }
    const value=.5*(y+z);
    return {n,sum:x,difference:value-x,absolute:abs,ratio:n&&x?(value-x)/x:null};
  }
  const screen=i=>(i%w+left+.5)/W<.79;
  const record=ids=>{
    const all=slice(ids),west=slice(ids.filter(screen)),east=slice(ids.filter(i=>!screen(i)));
    const cuts=[5,10,20,50,100].map(ceiling=>{
      const extreme=i=>Math.max(whole[i],a[i],b[i])>ceiling;
      const spokes=slice(ids.filter(extreme)),rest=slice(ids.filter(i=>!extreme(i)));
      assert.equal(spokes.n+rest.n,ids.length);
      assert(Math.abs(spokes.sum+rest.sum-all.sum)<.00001);
      return {ceiling,spokes,rest};
    });
    return {all,west,east,cuts};
  };
  const perTarget=Object.fromEntries(rows.map(m=>[m.key,record(m.indices)]));
  const tread=rows.filter(m=>/^(stone|edge|band)/.test(m.key)).flatMap(m=>m.indices);
  const total=record(Array.from({length:whole.length},(_,i)=>i));
  return {total,tread:record(tread),perTarget};
}
function pair(records){
  const out=[];
  for(let i=1;i<=4;i++)for(const target of ['band','edge']){
    const stone=records.find(r=>r.key==='stone'+i),face=records.find(r=>r.key===target+i);
    const values={};
    for(const setting of Object.keys(stone.pixels.values)){
      const a=stone.pixels.values[setting],b=face.pixels.values[setting];
      const den=stone.display.values[setting],edge=face.display.values[setting];
      values[setting]={meanDifference:a.mean-b.mean,meanContrast:(a.mean-b.mean)/(a.mean+b.mean),
        medianContrast:(a.mid-b.mid)/(a.mid+b.mid),displayDifference:den.mean-edge.mean};
    }
    out.push({stone:stone.key,other:face.key,values});
  }
  return out;
}
async function run(root,tag,extra){
  const frames=[];
  for(const axis of ['neutral','up','right',...(extra?['partial']:[])]){
    frames.push(await load(root,tag+'-'+axis));
  }
  const rec=held(frames),{rows,used}=masks(rec);
  const measured=rows.map(m=>measure(m,frames)),pairs=pair(measured);
  const dest=path.join(root,tag+'-angle');
  const influence=sensitivity(rows,frames);
  const [width,height]=rec.size;
  const pixels=Buffer.from(frames[0].codes);
  for(let i=0;i<used.length;i++){
    const ink=used[i]&&rows[used[i]-1].colour;
    for(let k=0;k<3;k++)pixels[3*i+k]=Math.round(pixels[3*i+k]*.4+(ink?.[k]||0)*.6);
  }
  await sharp(pixels,{raw:{width,height,channels:3}}).png().toFile(dest+'.png');
  const data={method:'Fixed air–water masks on the mean plane. Predicted recovery of unpolarised light uses raw linear luminance only.',
    tags:frames.map(f=>f.name),size:rec.size,clip:rec.clip,fullSize:rec.fullSize,camera:rec.camera,
    seed:rec.seed,device:rec.device,settings:frames.map(f=>f.rec.parts.analyser),samples:rec.samples,measured,pairs,influence};
  fs.writeFileSync(dest+'.json',JSON.stringify(data,null,2)+'\n');
  console.log('Area, count, raw Y neutral, up, right, signed average error %, absolute difference in display levels');
  for(const m of measured){
    console.log(m.key,m.n,...Object.values(m.pixels.values).slice(0,3).map(a=>a.mean.toFixed(5)),
      (100*m.pixels.meanRelativeError).toFixed(2),m.display.crossedAbs.mean.toFixed(2));
  }
  console.log('Linear Michelson contrast against stone, by analyser');
  for(const row of pairs)console.log(row.other,...Object.values(row.values).map(v=>v.meanContrast.toFixed(3)));
}
if(require.main===module)run(process.argv[2],process.argv[3],process.argv[4]==='--partial')
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={held,masks,measure,pair,run,sensitivity};
