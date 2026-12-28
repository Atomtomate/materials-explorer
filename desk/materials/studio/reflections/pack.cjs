// Run from the studio directory after render.py. The optional 'partial' argument allows previewing a render in progress.
const fs=require('node:fs'),crypto=require('node:crypto')
const {isDeepStrictEqual:equal}=require('node:util')
const sharp=require('../../../../tools/browser.cjs').dependency('sharp')
const base='.work/reflections/', dir='reflections/'
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const config=require('./rooms.json'),meters=read(base+'grey.json')
const partial=process.argv.includes('partial')
const out=(partial?base:dir)+'views/',images=new Map()
const sum=bytes=>crypto.createHash('sha256').update(bytes).digest('hex')
const shots={case:[2000,15],angle:[1570,12],handle:[1250,14],lift:[1250,14],balls:[760,15]}
async function pack(bytes,name,width,q=92){
 const im=sharp(bytes)
 if(width)im.resize(width)
 const webp=await im.webp({quality:q,effort:5,smartSubsample:true}).toBuffer()
 images.set(name+'.webp',webp)
 return sum(webp)
}
function preview(){
 // Resolve images beside preview.js. Missing views must never fall back to the release.
 fs.writeFileSync(base+'preview.html',`<!doctype html>
<meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Reflection preview</title>
<style>body{background:#181818;color:#eee;font:16px system-ui} img{max-width:100%;display:block}</style>
<h1>Reflection preview</h1>
<script src="preview.js"></script>
<script>
for(const [id,room] of Object.entries(window.testRooms.rooms)){
 const views=Object.keys(room.views)
 if(room.views.case)views.push('module')
 for(const view of views){
  const image=new Image(),label=document.createElement('h2')
  label.textContent=image.alt=room.name+' · '+view
  image.src='views/'+id+'-'+view+'.webp'
  document.body.append(label,image)
 }
}
</script>\n`)
}
;(async()=>{
 const manifest={model:'Nocturne / Brass in use',renderer:'Cycles',exposureEV:1.35,view:'AgX - Medium High Contrast',albedo:0.18,rooms:{}}
 const previous=fs.existsSync(dir+'measurements.json')?read(dir+'measurements.json').rooms:{}
 for(const [id,room] of Object.entries(config)){
  const {config:tested,sourceHash,...card}=meters[id]||{}
  if(!equal(room,tested)||!(card.Y>0&&Math.abs(card.Y/meters.control?.Y-1)<=.005))throw Error('Grey card check failed for '+id)
  const record=manifest.rooms[id]={...room,card,views:{}}
  const source=room.map?sum(fs.readFileSync(dir+'rigs/'+room.map)):null
  if(room.map)record.sourceHash=source
  const {views,...prior}=previous[id]||{}
  const legacy=sourceHash===undefined
  if((legacy?prior.sourceHash??null:sourceHash)!==source)throw Error('Panorama changed. Recalibrate '+id)
  // Before per-view receipts, only the published room and shot can corroborate an old attempt.
  const unchanged=legacy&&equal({...prior,views:{}},record)
  for(const [camera,[width,samples]] of Object.entries(shots)){
   const key=id+'-'+camera,file=base+key+'.png',receipt=file+'.json'
   if(!fs.existsSync(file)&&partial)continue
   const png=fs.readFileSync(file),old=views?.[camera]
   const {format,width:w,height}=await sharp(png).metadata()
   if(format!=='png'||w!==width||height!==(camera==='balls'?258:width*.6))throw Error('Recheck '+file)
   if(fs.existsSync(receipt)){
    const expected={room:id,camera,width,samples,meter:{...meters[id],sourceHash:source},sha256:sum(png)}
    if(!equal(read(receipt),expected))throw Error('Render receipt mismatch. Re-render '+key)
   }else if(!unchanged||old?.width!==width||old.height!==height||old.samples!==samples){
    throw Error('Missing render receipt for '+key+'. Re-render this view with the current calibration.')
   }
   record.views[camera]={width,height,samples,sha256:await pack(png,key,null,camera==='case'?94:92)}
   if(camera==='case')await pack(png,id+'-module',1120)
  }
 }
 for(const name of ['empty_workshop','pump_house']){
  const src='.work/rooms/'+name+'.png'
  if(fs.existsSync(src))await pack(fs.readFileSync(src),name)
 }
 // Complete every input check and encode before replacing any published image.
 fs.mkdirSync(out,{recursive:true})
 for(const [name,bytes] of images){
  const dest=out+name
  if(!fs.existsSync(dest)||!bytes.equals(fs.readFileSync(dest)))fs.writeFileSync(dest,bytes)
 }
 if(!partial){
  fs.writeFileSync(dir+'measurements.json',JSON.stringify(manifest,null,2)+'\n')
  fs.writeFileSync(dir+'measurements.js','window.testRooms='+JSON.stringify(manifest)+';\n')
 }else{
  fs.writeFileSync(base+'preview.js','window.testRooms='+JSON.stringify(manifest)+';\n')
  preview()
 }
 console.log('Prepared '+images.size+' images.'+(partial?' Open '+base+'preview.html':''))
})().catch(err=>{console.error(err);process.exit(1)})
