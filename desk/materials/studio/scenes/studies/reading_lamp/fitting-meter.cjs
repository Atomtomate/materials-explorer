#!/usr/bin/env node
'use strict';
// Indices are in the native renders after AgX and WebP. This measures a
// display difference on this lamp at this angle, not a physical reflectance.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const dir=path.join(__dirname,'evidence/fitting');
const scratch=path.resolve(__dirname,'../../../.work/study-reading_lamp/spring/inspection');
async function reader(stem,size,raw){
  const file=raw?path.resolve(__dirname,'../../../.work/study-reading_lamp/spring/plates',stem+'.png'):
                   path.join(dir,stem+'.webp');
  let png=sharp(file).removeAlpha();
  if(size)png=png.resize(size);
  const {data,info}=await png.raw().toBuffer({resolveWithObject:true});
  assert.equal(info.channels,3);
  const luma=(x,y)=>{
    assert(x>=0&&y>=0&&x<info.width&&y<info.height);
    const j=(Math.floor(y)*info.width+Math.floor(x))*3;
    return .2126*data[j]+.7152*data[j+1]+.0722*data[j+2];
  };
  const warmth=(x,y)=>{
    const j=(Math.floor(y)*info.width+Math.floor(x))*3;
    return data[j]-data[j+2];
  };
  return {luma,warmth,width:info.width,height:info.height};
}
const mean=v=>v.reduce((a,b)=>a+b)/v.length;
const round=n=>+n.toFixed(2);
function patch(photo,x0,y0,w,h){
  const values=[];
  for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++)
    values.push(photo.luma(x,y));
  return mean(values);
}
async function globe(raw) {
  for(const name of ['release','cool','cool-white','cool-ivory']){
    const image=await reader('pilot-dawn-bulb-'+name,null,raw);
    assert.deepEqual([image.width,image.height],[1066,780]);
    const a=patch(image,768,385,21,11),b=patch(image,768,403,21,11);
    const c=patch(image,717,375,18,18),d=patch(image,804,375,18,18);
    const glass=patch(image,807,439,38,25),liner=patch(image,510,362,38,25);
    console.log(name, 'window step',round(b-a),'flank to pane',round(d-c),
      'globe',round(glass),'lining',round(liner),'difference',round(glass-liner));
  }
}
async function relief(raw,plates) {
  // Same clear arcs and star centres as meter-finish.cjs. Average the
  // absolute difference between neighbours in one output pixel. Measure
  // the broad reflected sky separately from the fine decorated ground.
  const sd=a=>{const m=mean(a);return Math.sqrt(mean(a.map(x=>(x-m)**2)));};
  const top=x=>535+.037*x+.000096*x*x;
  const band=(x,y)=>{
    const t=y-top(x);
    return (t>18&&t<44)||(t>102&&t<124);
  };
  for(const plate of plates){
    assert(/^[a-z-]+$/.test(plate));
    const stem='dawn-macro-'+plate;
    for(const size of [1584,894,390]){
      const pic=await reader(stem,size,raw);
      const k=1584/pic.width;
      const runs=[],blue=[],metal=[],tint=[],glaze=[],shadow=[];
      for(let i=0;i<pic.width;i++)for(let j=0;j<pic.height;j++){
        const x=(i+.5)*k,y=(j+.5)*k;
        if(x>298&&x<446&&band(x,y)&&band(x,y+k)){
          runs.push(Math.abs(pic.luma(i,j)-pic.luma(i,j+1)));
          shadow.push(pic.luma(i,j));
        }
        if(x>941&&x<1120&&band(x,y)) {
          blue.push(pic.luma(i,j));
          glaze.push(-pic.warmth(i,j));
        }
        if(x>300&&x<560&&y>222&&y<441){
          metal.push(pic.luma(i,j));
          tint.push(pic.warmth(i,j));
        }
      }
      function span(x,y,r=10){
        const values=[];
        for(let i=Math.floor((x-r)/k);i<Math.ceil((x+r)/k);i++)
          for(let j=Math.floor((y-r)/k);j<Math.ceil((y+r)/k);j++)
            if(((i+.5)*k-x)**2+((j+.5)*k-y)**2<r*r)values.push(pic.luma(i,j));
        values.sort((a,b)=>a-b);
        const nth=p=>values[Math.floor(values.length*p)];
        return round(nth(.9)-nth(.1));
      }
      const stars=[span(860,719),span(1213,799)];
      const buttons=[span(686,683,12),span(1040,757,12)];
      assert([runs,blue,metal,tint].every(a=>a.length>80));
      console.log(stem,size,'blue step',round(mean(runs)),'panel SD',round(sd(blue)),
                  'metal luma',round(mean(metal)),'metal R−B',round(mean(tint)),
                  'star P90−P10',stars,'stud P90−P10',buttons,'blue B−R',round(mean(glaze)),
                  'sky−return',round(mean(blue)-mean(shadow)));
    }
  }
}
async function sizes(raw){
  fs.mkdirSync(scratch,{recursive:true});
  for(const fit of ['release','revised'])for(const [id,widths] of [
    ['bench-profile',[560,360,240]],['dawn-macro',[894,390]],['night-macro',[894,390]],
    ['dawn-part',[560,360,240]],['dawn-whole',[560,360,240]],['night-whole',[560,360,240]]]){
    const stem=id+'-'+fit;
    const src=raw?path.resolve(scratch,'../plates',stem+'.png'):path.join(dir,stem+'.webp');
    for (const w of widths)await sharp(src).resize(w).png().toFile(path.join(scratch,stem+'-'+w+'.png'));
  }
  console.log('Size proofs in .work/study-reading_lamp/spring/inspection');
}
(async()=>{
  const flags=process.argv.slice(2), raw=flags.includes('--png');
  const plates=flags.filter(n=>!n.startsWith('--'));
  await globe(raw);
  if(!flags.includes('--only-globe'))await relief(raw,plates.length?plates:[
    'release','alloy','rubbed','burnished','proposal','diecut','foilfit','glassfit','silverfit','highfit','revised'
  ]);
  if(flags.includes('--sizes'))await sizes(raw);
})().catch(err=>{console.error(err);process.exitCode=1;});
