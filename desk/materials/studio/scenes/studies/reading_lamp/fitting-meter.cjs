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
async function reader(stem,size,raw,unpack=false){
  const file=raw?path.resolve(__dirname,'../../../.work/study-reading_lamp/spring/plates',stem+'.png'):
                   path.join(dir,stem+'.webp');
  let png=sharp(file).removeAlpha();
  if(unpack){
    const {info,data}=await png.raw().toBuffer({resolveWithObject:true});
    const {width,height,channels}=info;
    assert.deepEqual([width,height,channels],[1584,1188,3]);
    png=sharp(data,{raw:{width,height,channels}});
  }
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
async function card(raw){
  for(const name of ['foil','bath','flint']){
    const image=await reader('pilot-bench-glint-veil-coin-inset-'+name,null,raw);
    assert.deepEqual([image.width,image.height],[1116,744]);
    const a=patch(image,524,197,36,26);
    const b=patch(image,450,421,36,26);
    const warmth={luma:image.warmth};
    const colour=-patch(warmth,524,197,36,26);
    console.log(name,'card Y′',round(a),'shadow Y′',round(b),
                'difference',round(a-b),'card B−R',round(colour));
  }
}
async function sweep(raw){
  // Replay only the blue pixels shared by both no-card plates. An
  // intensity-weighted centre is descriptive, not a fitted highlight.
  const cards=require('./fitting-data.js').lampFittings.cards;
  const control=await reader('bench-rose-release',null,raw);
  const revised=await reader('bench-rose-revised',null,raw);
  assert.deepEqual([control.width,control.height,revised.width,revised.height],[1440,960,1440,960]);
  const keep=[];
  for(let x=0;x<1440;x++)for(let y=0;y<960;y++){
    if(y<.36*x-36 || y>.29*x+475)continue;
    if(Math.max(control.warmth(x,y),revised.warmth(x,y))<-10)keep.push(y*1440+x);
  }
  assert(keep.length>100000);
  console.log('Same blue mask',keep.length,'pixels');
  for(const [name,base] of [['old',control],['img',revised]])for(const c of cards){
    const pic=await reader(c[name],null,raw);
    let sum=0,u=0,v=0,m=0,blue=0;
    for(const i of keep){
      const x=i%1440,y=(i-x)/1440;
      const excess=Math.max(0,pic.luma(x,y)-base.luma(x,y)-10);
      sum+=excess;
      u+=excess*x;v+=excess*y;
      m+=excess*pic.luma(x,y);
      blue-=excess*pic.warmth(x,y);
    }
    assert(sum>0);
    console.log(c[name],c.angle+'°','centre',round(u/sum),round(v/sum),
      'mean excess',round(sum/keep.length),'Y′',round(m/sum),'B−R',round(blue/sum));
  }
}
async function register(raw){
  const prefix='pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-';
  for(const name of ['mirror','mirror-facets','mirror-facets-crown','silver-facets-crown','mirror-facets-crown-sunray']){
    const image=await reader(prefix+name,null,raw);
    assert.deepEqual([image.width,image.height],[1116,837]);
    const field=patch(image,251,404,17,50);
    const tint=-patch({luma:image.warmth},251,404,17,50);
    const screws=[[432,166],[714,170]].map(([x,y])=>{
      const BminusR=[];
      for(let u=-25;u<=25;u++)for(let v=-25;v<=25;v++)if(u*u+v*v<625)
        BminusR.push(-image.warmth(x+u,y+v));
      return round(mean(BminusR));
    });
    console.log(name,'outer field Y′',round(field),'B−R',round(tint),'screw B−R',screws);
  }
}
async function elbow(raw,names){
  const prefix='pilot-dawn-curve-mixed-sweep-silk-poise-draw';
  for(const name of names.length?names:['draw','cast','cast-waist','lap','waist']){
    assert(['draw','cast','cast-waist','lap','waist'].includes(name));
    const image=await reader(prefix+(name==='draw'?'':'-'+name),null,raw);
    assert.deepEqual([image.width,image.height],[871,1118]);
    const dark=patch(image,332,390,36,32);
    const light=patch(image,488,361,31,31);
    // Straight lower length well above the collar. Sample across the
    // strokes and cancel the local linear part of the window reflection.
    const texture=[];
    for(let y=634;y<745;y++)for(let x=447;x<589;x++){
      const avg=(image.luma(x-2,y)+image.luma(x+2,y))*.5;
      texture.push(Math.abs(image.luma(x,y)-avg));
    }
    console.log(name,'dark',round(dark),'light',round(light),'difference',round(light-dark),
      'across draw',round(mean(texture)));
  }
}
async function aim(raw){
  const {motion}=require('./fitting-data.js').lampFittings;
  for (const pose of motion){
    const beam=await reader(pose.beam,null,raw),dark=await reader(pose.off,null,raw);
    assert.deepEqual([beam.width,beam.height,dark.width,dark.height],[1440,960,1440,960]);
    const center=pose.path[1];
    const x=Math.round(center[0]*beam.width),y=Math.round(center[1]*beam.height);
    const on=patch(beam,x-14,y-14,29,29),off=patch(dark,x-14,y-14,29,29);
    console.log(pose.angle+'°','atlas at',x,y,'off',round(off),'on',round(on),'rise',round(on-off));
    assert(on>off,'Darker at the selected target under power');
  }
}
async function contrastUnderPower(raw){
  // The dawn/off and midnight/on cases have different skies. Read the
  // same interior area of the bulb and reflector in each render. Inspect
  // clipping on the display here, and isolate the switch with aim().
  for(const light of ['dawn','night'])for(const recipe of ['release','revised']){
    const stem=light+'-macro-'+recipe;
    const image=await reader(stem,null,raw);
    assert.deepEqual([image.width,image.height],[1584,1188]);
    for (const [region,x0,y0] of [['globe',845,982],['lining',260,911]]) {
      const row=[];
      for(let y=y0;y<y0+100;y++)for(let x=x0;x<x0+108;x++)row.push(image.luma(x,y));
      const m=mean(row),sd=Math.sqrt(mean(row.map(v=>(v-m)**2)));
      console.log(stem,region,'Y′ mean / SD',round(m),round(sd),
        'Y′ >= 254',row.filter(v=>v>=254).length,'of',row.length);
    }
  }
  return relief(raw,['release','revised'],'night');
}
async function relief(raw,plates,light='dawn') {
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
    const stem=light+'-macro-'+plate;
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
      function span(x,y,r=10,hue=false){
        const values=[];
        for(let i=Math.floor((x-r)/k);i<Math.ceil((x+r)/k);i++)
          for(let j=Math.floor((y-r)/k);j<Math.ceil((y+r)/k);j++)
            if(((i+.5)*k-x)**2+((j+.5)*k-y)**2<r*r)
              values.push(hue?pic.warmth(i,j):pic.luma(i,j));
        if(hue)return round(mean(values));
        values.sort((a,b)=>a-b);
        const nth=p=>values[Math.floor(values.length*p)];
        return round(nth(.9)-nth(.1));
      }
      const stars=[span(860,719),span(1213,799)];
      const buttons=[span(686,683,12),span(1040,757,12)];
      const hues=[span(860,719,10,true),span(1213,799,10,true)];
      assert([runs,blue,metal,tint].every(a=>a.length>80));
      console.log(stem,size,'blue step',round(mean(runs)),'panel SD',round(sd(blue)),
                  'metal luma',round(mean(metal)),'metal R−B',round(mean(tint)),
                  'star P90−P10',stars,'star R−B',hues,'stud P90−P10',buttons,'blue B−R',round(mean(glaze)),
                  'sky−return',round(mean(blue)-mean(shadow)));
    }
  }
}
async function sampling(raw){
  const cropSet=[
    ['window',941,top=>top+20,1120,top=>top+42],
    ['shadow',298,top=>top+20,446,top=>top+42],
    ['brass',300,()=>222,560,()=>441],
    ['glass',825,()=>933,1040,()=>1064]
  ];
  for (const recipe of ['release','revised'])for(const width of [1584,894,390]){
    const name='dawn-macro-'+recipe;
    const a=await reader(name,width,raw),b=await reader('fine-'+name,width,raw);
    const k=1584/a.width;
    for(const [region,x0,lo,x1,hi] of cropSet){
      const diff=[],stepA=[],stepB=[];
      for(let i=0;i<a.width;i++){
        const x=(i+.5)*k;
        if(x<x0||x>x1) continue;
        const t=535+.037*x+.000096*x*x;
        for(let j=0;j<a.height-1;j++){
          const y=(j+.5)*k;
          if(y<lo(t)||y+k>=hi(t))continue;
          diff.push(Math.abs(a.luma(i,j)-b.luma(i,j)));
          stepA.push(Math.abs(a.luma(i,j)-a.luma(i,j+1)));
          stepB.push(Math.abs(b.luma(i,j)-b.luma(i,j+1)));
        }
      }
      assert(diff.length>80);
      diff.sort((x,y)=>x-y);
      console.log(recipe,width,region,'mean |ΔY′|',round(mean(diff)),
        'P95',round(diff[Math.floor(diff.length*.95)]),
        'steps 28 → 112',round(mean(stepA)),round(mean(stepB)));
    }
  }
}
async function codec(stems){
  // Decode before resizing. WebP and PNG must see the same Lanczos
  // filter and input dimensions, including at the smallest phone width.
  for(const stem of stems){
    assert(/^[a-z-]+$/.test(stem));
    for(const width of [1584,894,390]){
      const raw=await reader(stem,width,true,true);
      const encoded=await reader(stem,width,false,true);
      const scale=1584/width;
      const stats=[['blue',[]],['brass',[]],['stars',[]]];
      for(let x=0;x<width;x++){
        const X=(x+.5)*scale;
        if(X<277||X>1290)continue;
        const top=535+.037*X+.000096*X*X;
        for(let y=0;y<raw.height-1;y++){
          const Y=(y+.5)*scale;
          const h=Y-top;
          const area=X>=298&&X<446&&h>18&&h+scale<44?0:
             X>300&&X<560&&Y>222&&Y+scale<441?1:
             Math.hypot(X-860,Y-719)<63||Math.hypot(X-1213,Y-799)<63?2:-1;
          if(area<0)continue;
          const source=raw.luma(x,y),proof=encoded.luma(x,y);
          stats[area][1].push([Math.abs(source-proof),Math.abs(source-raw.luma(x,y+1)),
            Math.abs(proof-encoded.luma(x,y+1))]);
        }
      }
      for(const [region,rows] of stats){
        assert(rows.length>150);
        const delta=rows.map(r=>r[0]).sort((a,b)=>a-b);
        const values=[mean(delta),delta[Math.floor(.95*delta.length)],
                      mean(rows.map(r=>r[1])),mean(rows.map(r=>r[2]))].map(round);
        console.log(stem,width,region,'|ΔY′| mean / P95, vertical step PNG / WebP',...values);
      }
    }
  }
}
async function sizes(raw){
  fs.mkdirSync(scratch,{recursive:true});
  for(const fit of ['release','revised'])for(const [id,widths] of [
    ['fine-dawn-macro',[894,390]],['bench-profile',[560,360,240]],['dawn-macro',[894,390]],['night-macro',[894,390]],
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
  if(flags.includes('--codec'))return await codec(plates.length?plates:[
    'dawn-macro-release','dawn-macro-revised','fine-dawn-macro-release','fine-dawn-macro-revised']);
  if(flags.includes('--night'))return await contrastUnderPower(raw);
  if(flags.includes('--only-clutch'))return await register(raw);
  if(flags.includes('--only-neck'))return await elbow(raw,plates);
  if(flags.includes('--samples'))return await sampling(raw);
  if(flags.includes('--only-glint'))return await card(raw);
  if(flags.includes('--strip'))return await sweep(raw);
  if(flags.includes('--only-aim'))return await aim(raw);
  await globe(raw);
  if(!plates.length&&!flags.includes('--only-globe')){
    await card(raw);
    await sweep(raw);
    await register(raw);
    await elbow(raw,[]);
    await aim(raw);
  }
  if(!flags.includes('--only-globe'))await relief(raw,plates.length?plates:[
    'release','alloy','rubbed','burnished','proposal','diecut','foilfit','glassfit','silverfit','middlefit','highfit','revised'
  ]);
  if(flags.includes('--sizes'))await sizes(raw);
})().catch(err=>{console.error(err);process.exitCode=1;});
