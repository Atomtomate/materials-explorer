'use strict';
const {launch}=require('../../../../../tools/browser.cjs');
const path=require('node:path');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const out=path.resolve(process.argv[2]||'.work');
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await launch();
 try{
   const p=await browser.newPage();
   const errors=[];
   p.on('pageerror',e=>errors.push(String(e)));
   p.on('requestfailed',r=>errors.push(r.url()));
   await p.goto(pathToFileURL(path.resolve(__dirname,'../index.html')).href);
   const screen=async(w,h,name)=>{
     await p.setViewportSize({width:w,height:h});
     await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].filter(el=>el.getAttribute('src')).map(img=>img.decode()));});
     const sizes=await p.evaluate(()=>{
       return [...document.querySelectorAll('body,.shell,main,button,select,.sample-cap,.prop,dd,.row,.topline,#body,dialog')].filter(el=>el.offsetWidth>0&&el.clientWidth<el.scrollWidth-1).map(el=>[el.id||el.className,el.clientWidth,el.scrollWidth]);
     });
     if(sizes.length)errors.push([w,name,sizes]);
     await p.screenshot({path:path.join(out,'study-'+name+w+'.png'),fullPage:!await p.locator('dialog').isVisible()});
   };
   for(const [w,h] of [[1420,930],[1024,768],[768,980],[390,844],[320,640]])await screen(w,h,'dial');
   await p.locator('#property-2').click();
   await p.locator('#second').selectOption('view.style');
   for(const [w,h] of [[320,680],[1366,820]])await screen(w,h,'cross');
   for(const id of ['inspect','shelf','spec']){
     await p.locator('#'+id).click();
     for(const [w,h] of [[1320,900],[340,690]])await screen(w,h,id);
     await p.keyboard.press('Escape');
   }
   await p.goto(pathToFileURL(path.resolve(__dirname,'../guide.html')).href);
   for(const [w,h] of [[320,680],[1260,840]])await screen(w,h,'guide');
   console.log(JSON.stringify(errors));
   if(errors.length)process.exitCode=1;
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
