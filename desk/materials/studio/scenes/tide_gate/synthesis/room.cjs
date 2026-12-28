'use strict';
// Re-read the three existing indoor comparisons. No new renders or conversions.
const path=require('node:path');
const assert=require('node:assert/strict');
const {digest,round}=require('./groups.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const studies=path.resolve(__dirname,'../../studies');
const pairs={
  paper:{folder:'atlas',prints:['opaque','stock'],size:[864,593],
    patches:{margin:[410,400,80,10],shade:[410,433,80,10],loupe:[0,125,40,79]},
    effect:v=>v.margin-v.shade},
  globe:{folder:'reading_lamp/evidence/fitting',prints:['pilot-dawn-bulb-release','pilot-dawn-bulb-cool'],size:[1066,780],
    patches:{pane:[804,375,18,18],flank:[717,375,18,18],upper:[768,385,21,11],lower:[768,403,21,11]},
    effect:v=>v.pane-v.flank},
  film:{folder:'star_glass/plates',prints:['physics-detail-refraction','physics-detail-coating'],size:[528,432],
    patches:{glare:[285,154,45,12]},effect:v=>v.glare}
};
async function read(id,config,stem){
  const filename=config.folder+'/'+stem+'.webp',file=path.join(studies,filename);
  const {data,info}=await sharp(file).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[...config.size,3]);
  const values=[];
  for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++){
    const v={};
    for(const [name,[x,y,w,h]] of Object.entries(config.patches)){
      // The control at the left edge stays still.
      const left=name==='loupe'?x:x+dx,top=name==='loupe'?y:y+dy;
      assert(left>=0&&top>=0&&left+w<=info.width&&top+h<=info.height);
      const points=[];
      for(let j=top;j<top+h;j++)for(let i=left;i<left+w;i++){
        const k=3*(j*info.width+i);
        points.push(.2126*data[k]+.7152*data[k+1]+.0722*data[k+2]);
      }
      const mid=Math.floor(points.length/2);
      if(id==='film')points.sort((a,b)=>a-b);
      v[name]=id==='film'?(points[mid]+points[points.length-1-mid])/2:
        points.reduce((s,n)=>s+n,0)/points.length;
    }
    values.push({dx,dy,v,effect:config.effect(v)});
  }
  // Exploratory diagonal from the upper gilt chart. Use identical pixels on both prints.
  // Three-pixel centre band and two two-pixel flanks. Sweep the row by one pixel.
  let line;
  if(id==='film')line=[-1,0,1].map(shift=>{
    const region=offsets=>{
      let sum=0;
      for(let x=292;x<=302;x++) for(const dy of offsets){
        const y=Math.round(132+(x-284)*17/23)+shift+dy;
        const k=3*(y*info.width+x);
        sum+=.2126*data[k]+.7152*data[k+1]+.0722*data[k+2];
      }
      return sum/(11*offsets.length);
    };
    const stroke=region([-1,0,1]),above=region([-5,-4]),below=region([4,5]);
    return {shift,stroke,above,below,gap:stroke-(above+below)/2};
  });
  return {filename,sha:digest(file),values,line};
}
async function inspect(){
  const output={};
  for(const [id,pair] of Object.entries(pairs)){
    const [a,b]=await Promise.all(pair.prints.map(p=>read(id,pair,p)));
    const delta=b.values.map((r,i)=>r.effect-a.values[i].effect);
    const summary=s=>({filename:s.filename,sha:s.sha,centre:s.values[12].v,line:s.line});
    output[id]={a:summary(a),b:summary(b),centre:delta[12],min:Math.min(...delta),max:Math.max(...delta)};
  }
  return JSON.parse(JSON.stringify(output,(k,v)=>typeof v==='number'?round(v):v));
}
if(require.main===module)inspect().then(out=>console.log(JSON.stringify(out,null,2)))
  .catch(error=>{console.error(error);process.exitCode=1;});
module.exports={inspect};
