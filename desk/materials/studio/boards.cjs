// Camera-aligned, full-width proof strips. No new painting or simulated highlights.
const sharp=require('../../../tools/browser.cjs').dependency('sharp')
const L='catalog/library/'
const views={
 blend:['wood_table_worn_Diffuse_4k.jpg',0,1450,425,2560,1536,'timber'],
 joiner:['Wood092_2K-JPG_Color.jpg',90,0,0,2048,1229,'grain-joiner'],
 burl:['T_wood-burl-figured-swirl-grain-polished-amber_BaseColor.png',0,0,0,2048,1229,'grain-burl']
}
const strip=(im,x,y,w,h)=>im.extract({left:x,top:y+Math.round(h*540/720),width:w,height:Math.round(h*164/720)})
async function save(key,layer,img){
 const target='plates/'+key+'-'+layer+'.webp'
 await img.resize(1920,262,{fit:'fill'}).webp({quality:95,effort:5,smartSubsample:true}).toFile(target)
}
;(async()=>{
 for(const [key,[file,rot,x,y,w,h,map]] of Object.entries(views)){
  await save(key,'raw',strip(sharp(L+file).rotate(rot),x,y,w,h))
  await save(key,'base',strip(sharp('.work/'+map+'.png'),0,0,w,h))
  const im=sharp('plates/'+key+'.webp'),m=await im.metadata()
  await save(key,'mounted',strip(im,0,0,m.width,m.height))
 }
})().catch(err=>{console.error(err);process.exit(1)})
