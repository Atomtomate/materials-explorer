'use strict';
// A single portable contact sheet to review spacing and continuity across a day.
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const M=require('../model.js');
const root=path.resolve(__dirname,'../..');
const base=path.join(root,'.work/star-glass');
const [arg,name,...extra]=process.argv.slice(2);
assert(!extra.length&&((arg==='--proof'&&name)||(!name&&[undefined,'--native','--atelier','--observatory'].includes(arg))),
  'Choose --native, --atelier, --observatory or --proof NAME');
const {screens:directory,picture,edition,width}=require('./pictures.cjs').review(name,
  arg==='--observatory'?'observatory':'atelier');
const native=arg==='--native';
const painted=arg&&!native;
const label=edition==='observatory'?'Observatory through the day':painted?'New day at the window':'A day at the window';
const section=painted?edition:'frames';
const image=id=>file(native?path.join(base,'bake/final',id+'.png'):picture(section,id).filename);
const frames=M.entries.map(({time})=>M.resolve(M.create(time)));
const card=f=>`<figure>
  <img src="${image(f.frame)}" width="${width}" height="${width*9/16}" alt="">
  <figcaption><time>${f.spec.mood.time}</time> ${f.name}
    <span class="${f.rig.reading.on?'on':''}">Lamp ${f.rig.reading.on?'on':'off'}</span>
  </figcaption>
</figure>`;
const html=`<!doctype html>
<html lang="en"><meta charset="utf-8"><title>The Star Glass · A day at the window</title>
<link rel="stylesheet" href="${file(path.join(root,'../../fonts.css'))}">
<style>
*{box-sizing:border-box}
body{margin:0 auto;width:1760px;padding:58px 62px 48px;background:#0e1726;color:#f5efdf;font:400 22px/1.4 'IBM Plex Sans',sans-serif}
header,footer,figcaption{display:flex;align-items:center;justify-content:space-between}
header{margin-bottom:28px;align-items:flex-end}
h1{font:450 70px/.97 'EB Garamond',serif;letter-spacing:-.03em;margin:12px 0 0}
h1 i{font-weight:400;color:#f2ca89}
p{margin:0;color:#ccdaea}
.eyebrow{font:500 17px/1.2 'IBM Plex Mono',monospace;text-transform:uppercase;letter-spacing:.11em;color:#e5c28d}
main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
figure{margin:0;min-width:0}
img{display:block;width:100%;height:auto;outline:1px solid #536275;outline-offset:-1px}
figcaption{padding:10px 0;justify-content:flex-start;gap:14px;font:450 29px/1.23 'EB Garamond',serif}
time{font:500 21px/1 'IBM Plex Mono',monospace;color:#f2ca89;border-right:1px solid #475569;padding-right:14px}
figcaption span{font:400 16px/1.25 'IBM Plex Sans',sans-serif;color:#a8bbce;margin-left:auto}
figcaption span::before{content:'';display:inline-block;width:10px;height:10px;border-radius:50%;border:1px solid #8da3bc;margin-right:8px}
figcaption .on::before{background:#ffcd7d;border-color:#ffcd7d;box-shadow:0 0 9px #edba7166}
header p{text-align:right;font-size:21px;max-width:39ch;color:#b5c7d9}
footer{padding-top:23px;margin-top:18px;border-top:1px solid #405068;font-size:18px;color:#b5c7d9}
</style>
<header><div><div class="eyebrow">Materials Explorer　 /　 Scenes　 /　 Mood</div>
<h1>The Star Glass　<i>A day at the window</i></h1></div>
<p>The same desk at 18 moments.<br>Camera, geometry and exposure stay fixed.</p></header>
<main>${frames.map(card).join('')}</main>
<footer><span>The reading lamp switches off at 06:15 and on at 19:15.</span><span>Observatory 01　 ·　 Blender Cycles　 ·　 AgX${painted?'　 ·　 Brushwork':''}</span></footer>
</html>`;
async function run(){
  fs.mkdirSync(directory,{recursive:true});
  const pageFile=path.join(directory,section+'-sequence.html');
  fs.writeFileSync(pageFile,html);
  const browser=await launch();
  try{
    const page=await browser.newPage({viewport:{width:1760,height:1010}});
    await page.goto(file(pageFile));
    await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));
    await settle(page);
    const ok=await page.evaluate(w=>document.images.length===18&&[...document.images].every(i=>i.naturalWidth===w)
      &&document.documentElement.scrollWidth===1760,width);
    assert(ok,'Missing frame or clipped board');
    const capture=await page.screenshot({fullPage:true});
    const result=await sharp(capture).webp({quality:95,effort:5,smartSubsample:true}).toFile(path.join(directory,label+'.webp'));
    await sharp(capture).resize(960).png().toFile(path.join(directory,section+'-sequence-review.png'));
    console.log('The Star Glass, 18 frames.',result.width,result.height,result.size);
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
