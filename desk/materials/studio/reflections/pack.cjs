// Run from the studio directory after render.py. The optional 'partial' argument allows previewing a render in progress.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const sharp=require('../../../../tools/browser.cjs').dependency('sharp')
const base='.work/reflections/', dir='reflections/', out=dir+'views/'
const config=require('./rooms.json'), meters=JSON.parse(fs.readFileSync(base+'grey.json'))
const partial=process.argv.includes('partial')
const sum=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const shots={case:[2000,15],angle:[1570,12],handle:[1250,14],lift:[1250,14],balls:[760,15]}
const pack=async(src,dest,width,q=92)=>{
 if(fs.existsSync(dest)&&fs.statSync(dest).mtimeMs>fs.statSync(src).mtimeMs)return
 const im=sharp(src)
 if(width)im.resize(width)
 await im.webp({quality:q,effort:5,smartSubsample:true}).toFile(dest)
}
;(async()=>{
 const manifest={model:'Nocturne / Brass in use',renderer:'Cycles',exposureEV:1.35,view:'AgX - Medium High Contrast',albedo:0.18,rooms:{}}
 for(const [id,room] of Object.entries(config)){
  const {config:tested,...card}=meters[id]
  if(JSON.stringify(room)!==JSON.stringify(tested)||Math.abs(card.Y/meters.control.Y-1)>.005)throw Error('Grey card check failed for '+id)
  const record=manifest.rooms[id]={...room,card,views:{}}
  if(room.map)record.sourceHash=sum(dir+'rigs/'+room.map)
  for(const [camera,[width,samples]] of Object.entries(shots)){
   const key=id+'-'+camera, file=base+key+'.png',dest=out+key+'.webp'
   if(!fs.existsSync(file)&&partial)continue
   const metadata=await sharp(file).metadata()
   if(metadata.width!==width||camera!=='balls'&&metadata.height!==width*.6)throw Error('Recheck '+file)
   await pack(file,dest,null,camera==='case'?94:92)
   if(camera==='case')await pack(file,out+id+'-module.webp',1120)
   record.views[camera]={width,height:metadata.height,samples,sha256:sum(dest)}
  }
 }
 for(const name of ['empty_workshop','pump_house']){
  const src='.work/rooms/'+name+'.png',dest=out+name+'.webp'
  if(fs.existsSync(src))await pack(src,dest)
 }
 if(!partial){
  fs.writeFileSync(dir+'measurements.json',JSON.stringify(manifest,null,2)+'\n')
  fs.writeFileSync(dir+'measurements.js','window.testRooms='+JSON.stringify(manifest)+';\n')
 }else fs.writeFileSync(base+'preview.js','window.testRooms='+JSON.stringify(manifest)+';\n')
 console.log('Prepared '+fs.readdirSync(out).length+' images.')
})().catch(err=>{console.error(err);process.exit(1)})
