'use strict';
// A single local plate with identical framing across all six pictures.
// Default: compare installed views. --proof NAME: judge two anchor images
// before committing to a full day. --process NAME: isolate the brush pass.
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const scene=path.resolve(__dirname,'..');
const [mode,label,...extra]=process.argv.slice(2);
assert(!extra.length&&(!mode||(mode==='--observatory'&&!label)||(['--proof','--process','--shade'].includes(mode)&&label)),
  'Choose --observatory, --proof NAME, --process NAME or --shade NAME');
const {screens:folder,picture:read,edition}=require('./pictures.cjs').review(label,
  mode==='--observatory'?'observatory':'atelier');
const shadowView=mode==='--shade',latest=edition==='observatory';
if(shadowView)assert(latest,'Choose a chamber with paired exposures');
const processView=mode==='--process';
const observations=[['0615-off','First light','06:15'],['0000-on','Midnight','00:00']];
const rows=shadowView?[
  ['physical','I','The Blender render','The two occlusion fields are active'],
  ['no-occlusion','II','Without ambient occlusion','Same shadows, reflections and brushwork, without the extra shading'],
  [edition,'III','With ambient occlusion','The same finish with both fields restored']
]:[
  ['paintings','I','The original paintings','The room that inspired the study'],
  processView?['physical','II','Light and materials','The Cycles render before brushwork']:
    latest?['atelier','II','The previous room','The earlier 3D study in the same light']:
    ['frames','II','The first model','The first lighting study in 3D'],
  [edition,'III','The new room','Cycles lighting and brushwork guided by the surfaces']
];
function picture(set,[id,title,hour]){
  const {filename:p}=read(processView&&set===edition?'print':set,id);
  return `<figure><img alt="${title}" src="${file(p)}">
    <figcaption><time>${hour}</time>${title}</figcaption></figure>`;
}
const markup=`<!doctype html>
<html lang="en"><meta charset="utf-8"><title>The Star Glass · Painting and model</title>
<link rel="stylesheet" href="${file(path.join(scene,'../../../fonts.css'))}">
<style>
*{box-sizing:border-box}
body{width:2180px;margin:0;padding:52px 68px;color:#f6edda;background:#0d1624;font:400 25px/1.35 'IBM Plex Sans',sans-serif}
header,footer,section>div{display:flex;align-items:baseline;gap:26px}
header{margin-bottom:20px;align-items:center}
h1,h2{font:450 85px/1.02 'EB Garamond',serif;letter-spacing:-.03em;margin:0}
header p,footer span{margin:0 0 0 auto;color:#b9c9de}
h2{font-size:48px;letter-spacing:-.015em}
small{font:500 27px/1.2 'IBM Plex Mono',monospace;letter-spacing:.08em;color:#e4b979}
section{padding:23px 0 31px;border-top:1px solid #495568}
section>div{margin:0 0 21px}
p{margin:0 0 0 auto;color:#c1cfdf;font-size:23px}
main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
figure{margin:0;position:relative}
img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;outline:1px solid #6c7484;outline-offset:-1px}
figcaption{display:flex;align-items:center;gap:17px;font-size:23px;color:#d4deed;margin:12px 0 0}
time{font:500 23px/1 'IBM Plex Mono',monospace;color:#f1cb8e}
footer{padding-top:26px;border-top:1px solid #495568;color:#e5c28d;font-size:23px}
</style>
<header><h1>The Star Glass</h1><p>Constellate　 /　 Materials Explorer　 /　 Scenes　 /　 Mood</p></header>
${rows.map(([set,n,title,desc])=>`<section><div><small>${n}</small><h2>${title}</h2><p>${desc}</p></div>
<main>${observations.map(entry=>picture(set,entry)).join('')}</main></section>`).join('')}
<footer>One observatory　 ·　 Two hours <span>The reading lamp is off at first light and on at midnight.</span></footer>
</html>`;
async function run(){
  fs.mkdirSync(folder,{recursive:true});
  const proof=path.join(folder,shadowView?'compare-occlusion.html':processView?'compare-brush.html':'compare-room.html');
  fs.writeFileSync(proof,markup);
  const browser=await launch();
  try{
    const page=await browser.newPage({viewport:{width:2180,height:1090}});
    await page.goto(file(proof));
    await page.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())));
    await settle(page);
    const ok=await page.evaluate(()=>document.images.length===6&&
      [...document.images].every(img=>img.naturalWidth>=1664)&&document.documentElement.scrollWidth===2180);
    assert(ok,'Missing image or clipped comparison');
    const capture=await page.screenshot({fullPage:true});
    const result=await sharp(capture).webp({quality:96,effort:5,smartSubsample:true}).toFile(path.join(folder,shadowView?'The two ray fields.webp':processView?'Cycles and brushwork.webp':'Painting and model.webp'));
    await sharp(capture).resize(1080).png().toFile(path.join(folder,shadowView?'occlusion-review.png':processView?'brush-review.png':'comparison-review.png'));
    console.log('Six complete pictures.',result.width,result.height,result.size);
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
