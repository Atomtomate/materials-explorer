// Blend matched material properties for the studio. Node + Sharp, no network.
// Source maps are archived in catalog/library and built by brass.cjs and veneer.cjs.
const fs=require('node:fs/promises'),sharp=require('../../../tools/browser.cjs').dependency('sharp')
const {max,min,abs,round,exp,pow,cos,sin}=Math
const lib='catalog/library/', w=2560,h=1536,N=w*h
const unit=x=>max(0,min(1,x)), byte=x=>max(0,min(255,round(x)))
const remap=(x,a,b)=>unit((x-a)/(b-a)), lerp=(a,b,t)=>a+(b-a)*t
const rgb=(rgb)=>sharp(rgb,{raw:{width:w,height:h,channels:3}})
const raw=(s,c)=>{if(!c)s=s.greyscale();return s.removeAlpha().raw().toBuffer()}
const proc=async n=>Promise.all(['color','response'].map(k=>raw(sharp('.work/'+n+'/'+k+'.png').resize(w,h),true)))
async function trial(){
 const [stock,mic]=await proc('veneer')
 const chips=await raw(sharp('.work/woodwork.png').resize(w,h),true)
 const [panel,fiber]=await Promise.all(['smoked_walnut_veneer','walnut_veneer'].map((name,t)=>Promise.all(['diff','rough','disp'].map((channel,i)=>{
  let n=t?2048:4096;
  return raw(sharp(lib+name+'_'+channel+(t?'_2k':'_4k')+'.jpg')
     .extract({left:0,top:0,width:n,height:round(n*.6)}).resize(w,h),i===0)
 }))))
 const [C,R,H]=panel, [V,vr,vh]=fiber
 const blur=await raw(rgb(stock).blur(3))
 return (weight,a,b)=>{
   for(let p=0;p<N;p++){
    let i=p*3
    const x=p%w,y=(p/w)|0
    const vertical=x<125||x>w-125, stile=vertical&&(y<1150||x<64||x>w-64)
    // Keep entire figured pieces together. Only the small structures cross the varnish.
    let j=stile?p:((y+1007)%h)*w+x, k=j*3
    let l=stile?V[k]-138:C[k]-184, detail=stock[i+1]-blur[p]
    let pores=mic[i]-128, d=stile?(vh[j]-92)*.55:(H[j]-136)*2.12
    let light=stile?112+l*3.1:102+l*1.72+(C[k+1]-C[k]+27)*.73
    let wear=unit((chips[i+1]-133)/61)*remap(172-chips[i+2],39,138)
    let cut=unit((stock[i+1]-blur[p]-30)/47)
    let abrasion=weight*(max(wear,cut))
    let gouge=unit((108-mic[i])/38)
    let mix=.33*weight, contrast=weight*(detail*.79+pores*.23)
    let r=lerp(light,stock[i],mix)+contrast
    let g=lerp(light*.625-3,stock[i+1],mix)+contrast*.86
    let blue=lerp(light*.39,stock[i+2],mix)+contrast*.67
    let tint=1-weight*gouge*.22
    a[i]=byte(lerp(tint*r,215,abrasion))
    a[i+1]=byte(lerp(tint*g,148,abrasion))
    a[i+2]=byte(lerp(tint*blue,87,abrasion))
    b[i]=byte(129+d*.77+pores*weight*.98-abrasion*80)
    b[i+1]=byte(67+(stile?(vr[j]-148)*.74:(R[j]-179)*1.48)+weight*(mic[i+1]-72)*.66+abrasion*80)
    b[i+2]=byte(lerp(210,mic[i+2],weight)*(1-abrasion))
   }
 }
}
async function veneer(){
 // One uninterrupted native-scale photograph. The second sample contributes worn pores
 // and scuff marks only. It never replaces the large-scale figure of the original piece.
 const crop=(mat,k,col,rotate=false)=>{
  const src=sharp(lib+mat+'_'+k+'_4k.jpg')
  if(rotate)src.rotate(90)
  return raw(src.extract({left:1450,top:425,width:w,height:h}),col)
 }
 const [C,H,R,D,S]=await Promise.all([
  crop('wood_table_worn','Diffuse',true),crop('wood_table_worn','Displacement',false),
  crop('wood_table_worn','Rough',false),crop('fine_grained_wood','Diffuse',true,true),
  crop('fine_grained_wood','Rough',false,true)
 ])
 const fine=await raw(rgb(D).blur(6))
 const local=await raw(rgb(C).blur(3))
 const glow=await raw(rgb(C).blur(43))
 const chips=await raw(sharp('.work/woodwork.png').resize(w,h),true)
 return (t,a,b)=>{
  for(let p=0;p<N;p++){
   const i=p*3,micro=D[i+1]-fine[p],grain=C[i+1]-local[p]
   const fresh=remap(micro,9,38)
   const cut=remap(chips[i+1],114,181)*remap(148-chips[i+2],16,135)
   const wear=unit(t*(fresh+cut))
   const patch=t*unit(.23+(D[i+1]-50)*.017+(R[p]-181)*.014)
   const contrast=(glow[p]-56)*.48 + grain*.24
   const swarf=wear*94+micro*t*.84
   const mult=1.04+t*.29-patch*.36
   a[i]=byte(C[i]*mult+contrast+swarf)
   a[i+1]=byte(C[i+1]*mult+contrast*.83+swarf*.85)
   a[i+2]=byte(C[i+2]*(mult+.36)+contrast*.53+swarf*.56)
   b[i]=byte(128+(H[p]-88)*1.57+grain*.42+t*.48*micro-wear*81)
   b[i+1]=byte(65+(R[p]-185)*.85+(S[p]-228)*t*.96+patch*60+wear*105)
   b[i+2]=byte(219-151*patch-199*wear)
  }
 }
}
async function brass(){
 const [C,P]=await proc('brass')
 const maps=await Promise.all(['Metal048C','Metal058B'].map(n=>Promise.all(['Color','Roughness','Displacement','Metalness'].map((k,i)=>raw(sharp(lib+n+'_1K-PNG_'+k+'.png'),!i)))))
 const [[gold,r1,h1,m1],[cu,r2,h2,m2]]=maps
 return (weight,a,b)=>{
  for(let p=0;p<N;p++){
   const x=p%w,y=(p/w)|0,i=p*3
   const j=(x&1023)*1024+(y&1023),k=j*3
   const l=((x+480)&1023)+((y+710)&1023)*1024,o=l*3
   const verd=remap(cu[o+1]-cu[o],-6,9)
   const oxide=.19*verd+.21*unit((h2[l]-126)/15)+.37*unit((246-m2[l])/62)+.62*(1-P[i+2]/255)+.19*(P[i+1]/255)
   const tarnish=unit(weight*(oxide+.27*(1-C[i]/255)+.12*remap(133-h1[j],1,21)))
   const loss=unit((tarnish-.39)*2.26)
   const z=remap(250-m1[j],0,88)
   const pooled=weight*.79
   const pit=unit((r1[j]-40)/95)*.45+unit((r2[l]-62)/54)*.35+unit((P[i]-92)/56)*.6
   const crustR=lerp(105,50,verd)*pit,crustG=lerp(48,100,verd)*pit,crustB=lerp(25,82,verd)*pit
   const ab=gold[k]-250
   a[i]=byte(lerp(lerp(212+ab*1.5,C[i],pooled)*(1-.36*tarnish),crustR,loss)-z*30)
   a[i+1]=byte(lerp(lerp(163+(gold[k+1]-224)*1.17,C[i+1],pooled)*(1-.47*tarnish),crustG,loss)-z*19)
   a[i+2]=byte(lerp(lerp(88+(gold[k+2]-152)*.7,C[i+2],pooled)*(1-.48*tarnish),crustB,loss)-z*9)
   b[i]=byte(129+(h1[j]-125)*1.25+(h2[l]-129)*loss*2.7+weight*(P[i]-128)*1.09)
   b[i+1]=byte(lerp(r1[j],P[i+1],pooled)+(r2[l]-78)*loss+tarnish*41+loss*34)
   b[i+2]=byte(lerp(m1[j],P[i+2],pooled)*(1-.63*loss))
  }
 }
}
async function build(fn){
 const dest=fn.name==='brass'?'metal':'timber'
 const mix=await fn()
 for(let n=0;n<5;n++){
   const a=Buffer.alloc(N*3),b=Buffer.alloc(N*3)
   mix(n/4,a,b)
   if(n===3){
    await rgb(a).png().toFile('.work/'+dest+'.png')
    await rgb(b).png().toFile('.work/'+dest+'-maps.png')
   }
   for(const [k,buffer] of [['color',a],['response',b]]){
   const sample=rgb(buffer).extract({left:fn.name==='brass'?496:0,top:fn.name==='brass'?264:808,width:1536,height:704})
    if(k==='color')await sample.webp({quality:94}).toFile('plates/'+dest+n+'.webp')
    else for(const [idx,key] of [[0,'height'],[1,'rough']])await sample.clone().extractChannel(idx).resize(960).webp({quality:91}).toFile('plates/'+dest+n+'-'+key+'.webp')
   }
 }
}
;(async()=>{
 for(const method of [veneer,brass])if(!process.argv[2]||process.argv[2]===method.name)await build(method)
})().catch(err=>{console.error(err);process.exit(1)})
