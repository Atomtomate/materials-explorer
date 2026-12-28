'use strict';
// A fixed-camera contact sheet from the actual viewer files. Match the film
// rectangles of the object studies but never enlarge or re-render a subject.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const M=require('../model.js');
const S=require('../trial/stage.cjs');

const target=require('../edition/inspection/targets.json');
const root=path.resolve(__dirname,'..');
const [flag,label,...extra]=process.argv.slice(2);
assert(!extra.length&&(!flag||(flag==='--proof'&&label)||(flag==='--observatory'&&!label)),
  'Pass no arguments, --observatory or --proof NAME');
const {screens:output,picture,edition,width}=require('./pictures.cjs').review(label,
  flag==='--observatory'?'observatory':'atelier');
const light=require('../trial/sample.cjs').meter(width);
const height=width*9/16;
const scale=x=>Math.round(x*width/target.width);
const patches=require('../frames/samples.js').patches.map(({name,x,y,w,h})=>
  ({name,x:scale(x),y:scale(y),w:scale(w),h:scale(h)}));
const observations=[
  ['06:15','off','Follow the low sun along the brass scale, then look for the spectrum on the curved page.'],
  ['12:00','off','The soft blue sky fills the shadows. Compare the pale face of the paper with the bright rim of the shade.'],
  ['19:45','on','The sky cools behind the lamp. The warm reflection on the right page now comes from the lamp above it.'],
  ['00:00','on','Follow the light from the shade through the steam above the cup to the gilt edge of the saucer.'],
  ['00:00','off','Only the reading lamp has changed. The page cools while the two stars stay bright inside the glass.']
];
function region(key){
  const [x,y,w,h]=target.views[key].find(v=>v.factor===2).rect;
  return [scale(x),scale(y),scale(x+w)-scale(x),scale(y+h)-scale(y)];
}
const rects=['star-glass','reading-lamp','atlas'].map(region);
const gridWidth=rects.reduce((sum,r)=>sum+r[2],120+2*24);
const latest=edition==='observatory';
function crop(url,[x,y,w,h],alt=''){
  assert(x>=0&&y>=0&&w>0&&h>0&&x+w<=width&&y+h<=height);
  return `<span class="crop" style="width:${w}px;height:${h}px"><img src="${url}" alt="${alt}"
    width="${width}" height="${height}" style="left:-${x}px;top:-${y}px"></span>`;
}
async function row([time,power,caption]){
  const spec=M.create(time,power);
  const {frame,name}=M.resolve(spec);
  const {filename,bytes}=picture(edition,frame);
  const readings=await light.sample(bytes);
  if(!label)assert.deepEqual(readings,require('../'+edition+'/samples.js').values[frame]);
  const url=file(filename);
  const sample=i=>{
    const {name,x,y,w,h}=patches[i];
    return `<div>${crop(url,[x,y,w,h])}<span>${name}</span><b>${readings[i].toFixed(1)}</b></div>`;
  };
  return `<section>
    <div>${crop(url,rects[0],'The two stars in their glass carrier')}<h2><time>${time}</time>${name}
      <small class="${power}">Lamp ${power}</small></h2></div>
    ${crop(url,rects[1],'The brass reading lamp')}
    <div class="paper">${crop(url,rects[2],'The open atlas')}<p>${caption}</p><div class="samples">${sample(1)}${sample(4)}</div></div>
  </section>`;
}
async function run(){
  fs.mkdirSync(output,{recursive:true});
  const proof=path.join(output,edition+'-details.html');
  const html=`<!doctype html>
<html lang="en"><meta charset="utf-8"><title>The Star Glass · At the desk</title>
<link rel="stylesheet" href="${file(path.join(root,'../../../fonts.css'))}">
<style>
*{box-sizing:border-box}
body{width:${gridWidth}px;margin:0;padding:52px 60px 42px;color:#f6edda;background:#0d1624;font:400 25px/1.35 'IBM Plex Sans',sans-serif}
header,footer,.samples,.samples>div,h2{display:flex;align-items:center}
h1,h2{font:450 85px/1 'EB Garamond',serif;letter-spacing:-.03em;margin:0}
header p,footer span{margin:0 0 0 auto;color:#b9c9de}
h2{font-size:39px;letter-spacing:-.015em;gap:21px;height:${rects[1][3]-rects[0][3]}px;padding-top:4px}
small,time,b{font:500 24px/1 'IBM Plex Mono',monospace;color:#f1cb8e}
small{font-size:20px;margin-left:auto;padding-top:3px}
small.off{color:#b4c5db}
section{display:grid;grid-template-columns:${rects.map(r=>r[2]+'px').join(' ')};gap:24px;padding:31px 0;border-top:1px solid #495568}
header{margin-bottom:26px}
.crop{display:block;position:relative;overflow:hidden}
img{display:block;position:absolute;max-width:none}
.paper{display:grid;grid-template-rows:${rects[2][3]}px 1fr ${patches[0].h+20}px}
p{margin:0}
.paper p{font-size:${latest?33:27}px;color:#d7e1ef;align-self:center;line-height:1.35}
.samples{border-top:1px solid #35435b;padding-top:19px;gap:64px}
.samples>div{flex:1;gap:16px;font-size:23px;color:#c5d3e6}
.samples b{margin-left:auto;font-size:25px}
footer{padding-top:27px;border-top:1px solid #495568;color:#e5c28d;font-size:20px}
</style>
<header><h1>At the desk</h1><p>The Star Glass　 /　 Morning to midnight　 /　 Original viewing scale</p></header>
${(await Promise.all(observations.map(row))).join('')}
<footer>One image pixel per output pixel<span>Mean relative luminance in two fixed ${patches[0].w} × ${patches[0].h} px samples　 ·　 Linear sRGB　 ·　 0–100</span></footer>
</html>`;
  fs.writeFileSync(proof,html);
  const browser=await launch();
  try{
    const page=await browser.newPage({viewport:{width:gridWidth,height:1100},deviceScaleFactor:1});
    await page.goto(file(proof));
    await page.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())));
    await settle(page);
    const layout=await page.evaluate(()=>{
      const view=img=>{
        const {x,y,width,height}=img.getBoundingClientRect();
        return [x,y,width,height,img.naturalWidth,img.naturalHeight];
      };
      return {images:document.images.length,width:document.documentElement.scrollWidth,
        offGrid:[...document.images].map(view).filter(([x,y,w,h,iw,ih])=>w!==iw||h!==ih||
          !Number.isInteger(x)||!Number.isInteger(y)),
        overflow:[...document.querySelectorAll('p,h2,section,.paper,.samples')]
          .filter(el=>el.clientWidth<el.scrollWidth-1||el.clientHeight<el.scrollHeight-1)
          .map(el=>[el.tagName,el.className,el.clientWidth,el.clientHeight,el.scrollWidth,el.scrollHeight])
      };
    });
    assert.deepEqual(layout,{images:25,width:gridWidth,offGrid:[],overflow:[]},'Check fixed-scale crop layout: '+JSON.stringify(layout));
    const capture=await page.screenshot({fullPage:true});
    const result=await sharp(capture).webp({lossless:true,effort:3}).toBuffer({resolveWithObject:true});
    const rgb=bytes=>sharp(bytes).removeAlpha().raw().toBuffer();
    assert.equal(S.hash(await rgb(capture)),S.hash(await rgb(result.data)));
    fs.writeFileSync(path.join(output,latest?'At the new desk.webp':'At the desk.webp'),result.data);
    await sharp(capture).resize(960).png().toFile(path.join(output,edition+'-desk-review.png'));
    console.log('Fifteen unscaled views and ten samples.',result.info.width,result.info.height,result.info.size);
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
