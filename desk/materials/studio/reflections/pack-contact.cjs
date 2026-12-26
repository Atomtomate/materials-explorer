// From studio, after rebuild-contacts.ps1. The partial flag is only for local proofing.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const {execFileSync}=require('node:child_process')
const sharp=require('../../../../tools/browser.cjs').dependency('sharp')
const base=path.join(__dirname,'../.work/joins'),out=path.join(__dirname,'seats')
const partial=process.argv.includes('partial')
const sum=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const rules=require('./junctions.json'),studio=require('./measurements.json')
const setups=['lamp','alcove','rake']
const record={model:'Nocturne / drawer',renderer:'Cycles',samples:16,junctions:rules,lights:{},plates:{}}
fs.mkdirSync(out,{recursive:true})
async function pack(key,width){
 const file=path.join(base,key+'.png'),dest=path.join(out,key+'.webp')
 if(partial&&!fs.existsSync(file))return
 const {width:w,height:h}=await sharp(file).metadata()
 if(width!==w||h!==width*.6)throw Error('Check '+key)
 if(!fs.existsSync(dest)||fs.statSync(dest).mtimeMs<=fs.statSync(file).mtimeMs)
  await sharp(file).webp({quality:94,effort:5,smartSubsample:true}).toFile(dest)
 record.plates[key]={width:w,height:h,sha256:sum(dest)}
}
;(async()=>{
 for(const room of setups){
  if(room==='alcove')record.lights.alcove=studio.rooms.alcove
  else{
   const card=JSON.parse(fs.readFileSync(path.join(base,room+'-grey.json')))
   if(Math.abs(card.Y/studio.rooms.control.card.Y-1)>.005)throw Error('Check card '+room)
   const source=rules.lighting[room].at(-1)
   if(JSON.stringify(card.config.lights.at(-1))!==JSON.stringify(source))throw Error('Check key '+room)
   record.lights[room]=card
  }
  for(const suffix of ['','-up','-open','-open-up','-bare'])await pack(room+'-pull'+(room==='alcove'?'':'-set')+suffix,1350)
  if(room!=='alcove')await pack(room+'-case-set',2000)
 }
 for(const v of ['foot','plate'])for(const state of ['','-set','-set-bare'])await pack('lamp-'+v+state,1350)
 if(!partial){
  const script=path.join(__dirname,'test-shadow.cjs')
  const proof={}
  for(const room of setups){
   const prefix=room+'-pull'+(room==='alcove'?'':'-set')
   proof[room]=JSON.parse(execFileSync(process.execPath,[script,prefix],{encoding:'utf8'}))
  }
  const {betweenPoses,clearControl}=proof.lamp.samples
  if(betweenPoses.upOverDown.visible<2||Math.abs(clearControl.upOverDown.visible-1)>.05)
   throw Error('Recheck moving shadow against reference strip')
  fs.writeFileSync(path.join(__dirname,'shadow.json'),JSON.stringify(proof,null,2)+'\n')
  const patches=Object.fromEntries(setups.map(room=>[room,['betweenPoses','upperMoulding'].map(k=>proof[room].samples[k].meanY)]))
  fs.writeFileSync(path.join(__dirname,'patches.js'),'window.drawerPatches='+JSON.stringify(patches)+';\n')
  fs.writeFileSync(path.join(__dirname,'contact-readings.json'),JSON.stringify(record,null,2)+'\n')
  console.log(betweenPoses)
 }
 console.log('Captured',Object.keys(record.plates).length,'contact plates.')
})().catch(err=>{console.error(err);process.exit(1)})
