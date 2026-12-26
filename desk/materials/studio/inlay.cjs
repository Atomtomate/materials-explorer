// Two more cabinet stock trials. Preserve native 2048-pixel samples with a 90 degree turn.
const sharp=require('../../../tools/browser.cjs').dependency('sharp')
const lib='catalog/library/', w=2048,h=1229
const byte=f=>Math.min(255,Math.max(0,Math.round(f)))
const read=(file,rot=0)=>sharp(lib+file).rotate(rot).extract({left:0,top:0,width:w,height:h}).removeAlpha().raw().toBuffer()
const rgb=a=>sharp(a,{raw:{width:w,height:h,channels:3}})
async function build(name){
 const burl=name!=='joiner'
 const [C,V,H,R,rough,disp]=await Promise.all([
  burl?read('T_wood-burl-figured-swirl-grain-polished-amber_BaseColor.png'):read('Wood092_2K-JPG_Color.jpg',90),
  read('Wood066_2K-JPG_Color.jpg'),read('Wood066_2K-JPG_Displacement.jpg'),read('Wood066_2K-JPG_Roughness.jpg'),
  read('Wood092_2K-JPG_Roughness.jpg',90),read('Wood092_2K-JPG_Displacement.jpg',90)
 ])
 if(name==='maple'){
  const swatch=await sharp(lib+'mapleA.png').resize(469,351).removeAlpha().raw().toBuffer()
  for(let y=0;y<240;y++)for(let x=86;x<1962;x++){
   const k=x-86,t=(k%938)<469?k%469:937-(k%938)
   const j=3*((y+40)*469+t),i=3*((y+h-289)*w+x)
   C[i]=byte(138+(swatch[j]-105)*.8)
  }
 }
 const A=Buffer.alloc(C.length),B=Buffer.alloc(C.length)
 const mean=await rgb(V).blur(5).raw().toBuffer()
 const blur=await rgb(C).blur(8).raw().toBuffer()
 for(let p=0,i=0;p<w*h;p++,i+=3){
  const pore=(V[i]-mean[i])*.57
  const mark=pore*.82+(C[i]-blur[i])*.26
  const turn=burl?(C[i]-138)*1.46:(C[i]-176)*2.1
  const light=turn+mark
  A[i]=byte((burl?103:128)+light)
  A[i+1]=byte((burl?50:77)+light*.72)
  A[i+2]=byte((burl?27:42)+light*.44)
  B[i]=byte(129+(H[i]-118)*.78+(burl?mark*.61:(disp[i]-169)*1.42))
  B[i+1]=byte((burl?64:95)+(R[i]-84)*1.44+(rough[i]-123)*1.64-pore*.68)
  B[i+2]=byte((burl?214:153)+pore)
 }
 for(const [suffix,buf] of [['',A],['-maps',B]])await rgb(buf).png().toFile('.work/grain-'+name+suffix+'.png')
}
;(async()=>{await build('maple');await build('burl');await build('joiner')})().catch(err=>{console.error(err);process.exit(1)})
