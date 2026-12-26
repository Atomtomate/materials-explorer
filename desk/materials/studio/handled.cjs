// Three photographed brass surfaces. The relief and wear maps below are estimates.
const sharp=require('../../../tools/browser.cjs').dependency('sharp')
const w=1344,h=503,raw=a=>sharp(a,{raw:{width:w,height:h,channels:3}})
const byte=v=>Math.min(255,Math.max(0,Math.round(v))),unit=v=>Math.min(1,Math.max(0,v))
;(async()=>{
 const sample=(name,sigma=0)=>{
  let s=sharp('catalog/library/'+name+'.png').removeAlpha()
  if(sigma)s=s.blur(sigma)
  return s.raw().toBuffer()
 }
 const [cup,base,med,plate,tarnish,oxide,satin,smooth]=await Promise.all([sample('cup'),sample('cup',43),sample('cup',2),sample('knocker'),sample('patina'),sample('cup',6),sample('satin'),sample('satin',18)])
 const C=Buffer.alloc(w*h*3),P=Buffer.alloc(w*h*3)
 const flip=(x,n)=>x%(n*2)<n?x%n:n-1-x%n
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const i=(x+w*y)*3,j=(x-235+665*(y-19))*3,k=(flip(x,808)+808*flip(y,102))*3
  // Feather single impressions into the coupon so the polish strokes never mirror.
  const feather=(sx,sy,sw,sh)=>unit(Math.min(x-sx,sx+sw-x,y-sy,sy+sh-y)/67)
  const a=feather(235,19,665,466),b=feather(296,41,1000,417)
  const t=(x-296+1000*(y-41))*3
  const pat=(a?a*(plate[j+1]-108):0)+(b?b*(satin[t+1]-smooth[t+1]):0), d=cup[i+1]-base[i+1], mark=cup[i+1]-med[i+1]
  const pit=unit((-d-10)/44),gloss=unit((pat-12)/44)
  const spot=unit((base[i+1]-oxide[i+1]-1)/23)
  const l=.73*d+.17*mark+1.12*pat-48*pit+gloss*10-spot*45
  const weather=unit((tarnish[k+1]-tarnish[k]-23)/40)*pit
  C[i]=byte(161+l-45*weather)
  C[i+1]=byte(139+l*.94-17*weather)
  C[i+2]=byte(87+l*.66+7*weather)
  P[i]=byte(128+mark*.49+d*.2-pit*51+pat*.11)
  P[i+1]=byte(88+pit*71-mark*.57-pat*.58-gloss*25+spot*41)
  P[i+2]=byte(226-pit*154+gloss*20-spot*106)
 }
 await raw(C).png().toFile('.work/rub-color.png')
 await raw(P).png().toFile('.work/rub-data.png')
})().catch(err=>{console.error(err);process.exit(1)})
