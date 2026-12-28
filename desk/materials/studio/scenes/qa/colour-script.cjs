'use strict';
// Flip the lamp at fixed time, then read the same 36 prints with all
// colour removed. Keep exposure constant in both rows and both proofs.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const M=require('../model.js');
const {review}=require('./pictures.cjs');

const linear=Float64Array.from({length:256},(_,i)=>{
  const t=i/255;
  return t<=.04045?t/12.92:((t+.055)/1.055)**2.4;
});
const display=u=>Math.round(255*(u<=.0031308?12.92*u:1.055*u**(1/2.4)-.055));

async function thumb(bytes){
  const rgb=await sharp(bytes).removeAlpha().toColourspace('srgb').resize(352,198,{kernel:'lanczos3'})
    .raw().toBuffer();
  const code=Buffer.alloc(352*198);
  for(let k=0;k<code.length;k++){
    const y=.2126*linear[rgb[3*k]]+.7152*linear[rgb[3*k+1]]+.0722*linear[rgb[3*k+2]];
    code[k]=display(y);
  }
  async function frame(pixels,channels){
    const png=await sharp(pixels,{raw:{width:352,height:198,channels}}).png().toBuffer();
    return 'data:image/png;base64,'+png.toString('base64');
  }
  return {colour:await frame(rgb,3),tone:await frame(code,1)};
}

async function make(label){
  const {screens,picture,edition}=review(label,'observatory');
  assert.equal(edition,'observatory');
  fs.mkdirSync(screens,{recursive:true});
  const moments=[];
  for(const {time} of M.entries){
    const auto=M.resolve(M.create(time)).rig.reading.on;
    const card={time,auto:auto?'on':'off'};
    for(const mode of ['off','on']){
      const {frame}=M.resolve(M.create(time,mode));
      const {bytes}=picture(edition,frame);
      card[mode]=await thumb(bytes);
    }
    moments.push(card);
  }
  assert.equal(moments.length,18);
  const fonts=file(path.resolve(__dirname,'../../../../fonts.css'));
  function markup(mode){
    const title=mode==='colour'?'The colour of a day':'The day in light and shade';
    const bands=[];
    for(let i=0;i<18;i+=6){
      const group=moments.slice(i,i+6);
      const hour=group.map(c=>'<time>'+c.time+'</time>').join('');
      const row=modeLamp=>'<span>'+modeLamp+'</span>'+group.map(c=>
        '<figure class="'+(c.auto===modeLamp?'selected':'')+'">'+
        '<img src="'+c[modeLamp][mode]+'" width="352" height="198" alt="'+c.time+', lamp '+modeLamp+'"></figure>').join('');
      bands.push('<section><b>Lamp</b>'+hour+row('off')+row('on')+'</section>');
    }
    return `<!doctype html>
<html lang="en"><meta charset="utf-8"><title>Star Glass · ${title}</title>
<link rel="stylesheet" href="${fonts}">
<style>
*{box-sizing:border-box}
body{background:#0d1523;color:#edebdf;width:2352px;margin:0;padding:52px 57px 49px;font:400 22px/1.35 'IBM Plex Sans',sans-serif}
header,footer{display:flex;align-items:flex-end;justify-content:space-between}
h1{font:450 70px/.96 'EB Garamond',serif;letter-spacing:-.03em;margin:12px 0 0}
p,figure{margin:0} header p{color:#c6d3e2;text-align:right;font-size:23px}
b,span,time,h2{color:#efc684;font:450 21px/1.25 'IBM Plex Mono',monospace}
b,h2{text-transform:uppercase;font-size:18px;letter-spacing:.11em;margin:0}
b,span{color:#a7bacd}
section{display:grid;grid-template-columns:66px repeat(6,352px);gap:10px;align-items:center;margin-top:30px}
figure{height:198px;position:relative}
figure.selected::after{content:'';position:absolute;left:0;bottom:-3px;background:#d9aa69;width:100%;height:3px}
img{display:block}
footer{font-size:20px;margin-top:38px;border-top:1px solid #354354;padding-top:21px;color:#c6d3e2}
</style>
<header><div><h2>The Star Glass　 /　 Mood studies</h2><h1>${title}</h1></div>
<p>Read across for the hour, down for the lamp.<br>The fine gold line follows the automatic switch.</p></header>
${bands.join('')}
<footer><p>One camera　 ·　 One room　 ·　 18 moments　 ·　 36 exposures</p>
<p>${mode==='colour'?'AgX and brushwork':'Luminance of the same prints, with no exposure adjustment'}</p></footer>
</html>`;
  }
  const pageFile=path.join(screens,'time-comparison-'+process.pid+'.html');
  const browser=await launch();
  try{
    const page=await browser.newPage({offline:true,viewport:{width:2352,height:1650}});
    for(const [mode,name] of [['tone','Light and shade'],['colour','Colour script']]){
      fs.writeFileSync(pageFile,markup(mode));
      await page.goto(file(pageFile)+'?'+mode);
      await page.evaluate(()=>Promise.all([...document.images].map(img=>img.decode())));
      await settle(page);
      const status=await page.evaluate(()=>({
        width:document.documentElement.scrollWidth,
        clipped:[...document.querySelectorAll('figure')].some(e=>e.getBoundingClientRect().right>innerWidth),
        matches:document.querySelectorAll('.selected').length,
        loaded:[...document.images].filter(el=>el.naturalWidth===352).length
      }));
      assert.deepEqual(status,{width:2352,clipped:false,matches:18,loaded:36});
      const full=await page.screenshot({fullPage:true});
      const target=path.join(screens,name+'.webp');
      await sharp(full).webp({quality:96,effort:5,smartSubsample:true}).toFile(target);
      console.log(mode,fs.statSync(target).size,target);
    }
  }finally{await browser.close();fs.rmSync(pageFile,{force:true});}
}
if(require.main===module)make(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});
module.exports={thumb,make};
