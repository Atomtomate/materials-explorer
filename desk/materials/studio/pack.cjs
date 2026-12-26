// Runtime plates and compact reusable crops. Run from this directory after bake.py.
const fs=require('node:fs/promises'), sharp=require('../../../tools/browser.cjs').dependency('sharp')
const views=['day','evening','rake','flat','new','oxblood','stamp','moth','press','drawer','pull','rim','blend','grown','burl','joiner','maple','rub','bare','touch','stored']
const angle=Array.from({length:13},(_,i)=>(i-6)*4).filter(a=>a).map(a=>'yaw'+a)
async function pack(key){
 const source='.work/'+key+'.png', meta=await sharp(source).metadata()
 const plate=(name,reader,q=91)=>reader.webp({quality:q,effort:5,smartSubsample:true}).toFile('plates/'+name+'.webp')
 const small=key.startsWith('yaw')
 await plate(key,sharp(source),small?84:key==='day'?94:92)
 if((views.indexOf(key)>=0&&views.indexOf(key)<7)||views.indexOf(key)>=12){
  let [x,y,w]=key==='stamp'||key==='oxblood'?[88,188,250]:key==='new'?[68,502,287]:[302,30,328]
  if(['blend','grown','burl','joiner','maple','rub'].includes(key))[x,y,w]=[790,501,292]
  if(['bare','touch','stored'].includes(key))[x,y,w]=[385,543,207]
  const scale=meta.width/1200
  await plate(key+'-chip',sharp(source).extract({left:Math.round(x*scale),top:Math.round(y*scale),width:Math.round(w*scale),height:Math.round(w*.73*scale)}).resize(180,132,{fit:'fill'}),86)
 }
 if(['rub','bare','stored','touch'].includes(key))await plate('module-'+key,sharp(source).resize(1120),92)
 if(key==='day'){
  await plate('module',sharp(source).resize(1120),91)
  await plate('dial',sharp(source).extract({left:779,top:60,width:1262,height:1230}).resize(760),91)
  await plate('grip',sharp(source).extract({left:183,top:1267,width:751,height:361}).resize(416),91)
 }
}
;(async()=>{
 await fs.mkdir('plates',{recursive:true})
 for(const key of (process.argv.length>2?process.argv.slice(2):[...views,...angle,...['touch','stored','bare','rub'].map(k=>'coupon-'+k)]))await pack(key)
})().catch(err=>{console.error(err);process.exit(1)})





