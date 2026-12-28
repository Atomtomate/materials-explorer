'use strict';
// A separate acceptance fixture. The original host pairs never use this path.
const assert=require('node:assert/strict');
const path=require('node:path');
const {read}=require('../../../trial/surfaces.cjs');
const {json,hash,source,sharp}=require('./measure.cjs');
const {mean,median}=require('./inspect.cjs');
const root=process.env.T2_MODEL5||'D:/Constellate-render-cache/TideGate/joint/model-5';
const signature={
  sun:'6c7b83a728538fe5ebb953ab28bde3127d6377d8f614e9138abd26a4a8c6e9a2',
  dawn:'6b7f42652492541baf2af719054b0052f113259ec308f0337eb498ea8a991dec',
  night:'90346bac420fbeaa7305c63a14710f2957b2a2704ff313620cc492f53d4a0926'
};
const model=mood=>{
  const file=path.join(root,mood+'.json');
  assert.equal(hash(file),signature[mood]);
  const data=json(file);
  for(const [name,digest] of Object.entries(data.source))
    assert.equal(hash(path.join(root,'code/scenes/tide_gate',name)),digest,name);
  return data;
};

function check(rec,device){
  const [panel,variant,mood,limit,seed]=rec.tag.split('-');
  assert.equal(panel,'watch');
  assert.equal(rec.survey,signature.sun);
  assert.equal(rec.reference,signature[mood]);
  const ref=model(mood);
  for(const k of ['mood','camera','view','size','device','version','seed','samples','volumeBounces',
                  'source','natural','lights','fit','craft','fittings','lightgroups','objects','faces','vertices'])
    assert.deepEqual(rec[k],ref[k],k);
  assert.deepEqual(rec.device,device);
  assert.equal(rec.seed,+seed);
  assert.equal(rec.volumeBounces,+limit);
  assert.deepEqual(rec.crop,[748,0,1004,152]);
  assert.equal(rec.parts.sky.treatment,'spire');
  assert.equal(rec.field.treatment,variant==='clear'?undefined:variant==='ledge'?'ledge':'spire');
  assert.equal(rec.field.boundaryFaces,['spire','clear'].includes(variant)?undefined:50);
  assert.equal(rec.field.volumes,variant==='clear'?0:42);
  assert.equal(rec.field.emitters,0);
  for(const [k,v] of Object.entries(rec.studySource))assert.equal(hash(source(k)),v,k);
}

function stripe(planes,w,left,top,mask){
  const [r,g,b]=planes;
  const at=(x,y)=>{
    const i=x-left+(y-top)*w;
    return .2126*r[i]+.7152*g[i]+.0722*b[i];
  };
  const rows={};
  for(let y=34;y<=44;y++){
    const a=Array.from({length:46},(_,i)=>at(872+i,y)).filter((v,i)=>!mask||!mask.has(872+i+1024*y));
    rows[y]={median:median(a),mean:mean(a),peak:Math.max(...a),count:a.length};
  }
  const adjacent=mean([37,38,40,41].map(y=>rows[y].median));
  const deficit=1-rows[39].median/adjacent;
  // A clear patch at the upper edge checks the nearby stars separately.
  const stars=[];
  for(let y=1;y<19;y++)for(let x=753;x<999;x++)stars.push([at(x,y),x,y]);
  const topPixels=stars.sort((a,b)=>b[0]-a[0]).slice(0,8);
  return {rows,adjacent,deficit,topPixels};
}

function parent(mood){
  const file=path.join(root,mood+'.exr'),ref=model(mood);
  assert.equal(hash(file),ref.files[mood+'.exr']);
  const planes=read(file,1024,576);
  return {signature:signature[mood],exr:ref.files[mood+'.exr'],
          stripe:stripe(['R','G','B'].map(k=>planes['Linear.'+k]),1024,0,0)};
}
const result=f=>stripe(f.passes.combined,f.w,...f.rec.crop.slice(0,2));

// Separate a row-wide change from a few bright or noisy samples. Compare
// each pixel only with its own immediate column. Drop a column when the
// clear-star mask hits one of the five pixels used for that contrast.
function continuity(f,mask=new Set()){
  const [l,t]=f.rec.crop;
  const at=(x,y)=>{
    const i=x-l+(y-t)*f.w;
    return [.2126,.7152,.0722].reduce((s,c,k)=>s+c*f.passes.combined[k][i],0);
  };
  const out={};
  for(let y=36;y<=42;y++){
    const values=[];
    let run=0,longest=0;
    for(let x=872;x<=917;x++){
      if([-2,-1,0,1,2].some(d=>mask.has(x+(y+d)*1024))){
        run=0;
        continue;
      }
      const m=mean([-2,-1,1,2].map(d=>at(x,y+d)));
      const value=m>0?1-at(x,y)/m:0;
      values.push(value);
      run=value>.2?run+1:0;
      longest=Math.max(longest,run);
    }
    out[y]={n:values.length,median:median(values),fractionOver20:mean(values.map(v=>Number(v>.2))),
            longestOver20:longest};
  }
  return out;
}

function starTest(items){
  const image=k=>items['watch-'+k+'-night-5-1827'];
  const at=(f,x,y)=>{
    const i=x-f.rec.crop[0]+y*f.w;
    return [.2126,.7152,.0722].reduce((s,c,k)=>s+c*f.passes.combined[k][i],0);
  };
  const samples=[];
  for(let y=34;y<=44;y++)for(let x=872;x<=917;x++)samples.push([at(image('clear'),x,y),x,y]);
  const threshold=5*median(samples.map(a=>a[0]));
  const bright=samples.filter(a=>a[0]>threshold).sort((a,b)=>b[0]-a[0]);
  const mask=new Set(bright.map(([,x,y])=>x+y*1024));
  const cases={};
  for(const name of ['clear','spire','tight','ledge']){
    const f=image(name), s=stripe(f.passes.combined,f.w,...f.rec.crop.slice(0,2),mask);
    cases[name]={row39:s.rows[39].median,adjacent:s.adjacent,deficit:s.deficit,columns:continuity(f,mask),
                 atBrightest:bright.slice(0,6).map(([,x,y])=>at(f,x,y))};
  }
  return {threshold,masked:mask.size,total:samples.length,brightest:bright.slice(0,6),cases};
}
async function notch(f){
  const [l,t,r,b]=f.rec.crop;
  assert(l<=951 && t<=56 && r>=958 && b>=61);
  const {data,info}=await sharp(f.png).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.channels,3);
  assert.equal(info.width,f.w);
  function profile(printed){
    const at=(x,y)=>{
      const i=x-l+(y-t)*f.w;
      return [.2126,.7152,.0722].reduce((s,c,k)=>s+c*(printed?data[3*i+k]:f.passes.combined[k][i]),0);
    };
    const samples=Array.from({length:5},(_,j)=>Array.from({length:7},(_,i)=>at(951+i,56+j)));
    const deficits=samples[2].map((v,i)=>1-v/Math.min(samples[0][i],samples[4][i]));
    assert(deficits.every(Number.isFinite));
    return {meanByRow:samples.map(mean),deficits,firstSix:mean(deficits.slice(0,6)),allSeven:mean(deficits)};
  }
  return {linear:profile(false),print:profile(true)};
}

function transfer(folder){
  const file=path.join(folder,'transfer.json'),fig=path.join(folder,'atlas.json');
  const rec=json(file),readout=json(fig),parent=model('sun');
  assert.equal(rec.reference,signature.sun);
  assert.equal(rec.masks,hash(path.join(folder,'transfer.npz')));
  assert.equal(rec.sight,hash(path.join(root,'code/scenes/tide_gate/bench/sight.py')));
  assert.equal(readout.masks,rec.masks);
  assert.equal(readout.script,hash(source('atlas.py')));
  for(const [name,value] of Object.entries(rec.source))assert.equal(hash(source(name)),value,name);
  for(const k of ['baselineArm','trialArm'])assert.deepEqual(rec.arms[k],parent[k]);
  for(const k of ['sun','spots'])assert.deepEqual(rec.replay[k],parent[k]);
  assert.deepEqual(rec.natural,parent.natural);
  assert.equal(rec.spiral.physical,parent.sun.eye.total);
  assert.equal(rec.spiral.assembly.clear.camera,parent.sun.eye.clear);
  assert.equal(rec.spiral.assembly.clear.incoming,parent.sun.glint.clear);
  assert.equal(rec.spiral.originalArm.clear.camera,parent.baselineArm.eye);
  assert.equal(rec.spiral.originalArm.clear.incoming,parent.baselineArm.glint);
  assert.equal(rec.spiral.nestedArm.clear.camera,parent.trialArm.eye);
  assert.equal(rec.spiral.nestedArm.clear.incoming,parent.trialArm.glint);
  for(const grid of ['spiral','grid181','grid361']){
    const row=rec[grid];
    for(const arm of ['originalArm','nestedArm','assembly']){
      const {clear,intersection:q,rejectedOnReturn}=row[arm];
      assert.equal(clear.water,q.both+q.waterOnly);
      assert.equal(clear.mirror,q.both+q.mirrorOnly);
      assert.equal(clear.incoming-rejectedOnReturn,clear.mirror);
      assert.equal(q.waterOnly+q.mirrorOnly+q.both+q.neither,row.physical);
    }
  }
  return {...rec,record:hash(file),atlas:hash(fig),figure:readout.figure};
}

module.exports={signature,check,parent,result,starTest,continuity,notch,transfer};
if(require.main===module){
  const [dir,...tags]=process.argv.slice(2);
  for(const m of ['dawn','night']){
    const s=parent(m).stripe;
    console.log('model-5',m,s.rows[39].median,s.adjacent,s.deficit,s.topPixels.slice(0,2));
  }
  for(const tag of tags){
    const src=require('./measure.cjs').frame(dir,tag);
    check(src.rec,src.rec.device);
    const s=result(src);
    console.log(tag,s.rows[39].median,s.adjacent,s.deficit,s.topPixels.slice(0,2));
  }
}
