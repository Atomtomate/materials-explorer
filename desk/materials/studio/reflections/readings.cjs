// Sample the rendered patch occupied by the word MUSIC before its live type is added.
const sharp=require('../../../../tools/browser.cjs').dependency('sharp'),fs=require('node:fs'),crypto=require('node:crypto')
const {rooms}=require('./measurements.json')
const linear=q=>q<.04045?q/12.92:((q+.055)/1.055)**2.4
const Y=(r,g,b)=>.2126*linear(r/255)+.7152*linear(g/255)+.0722*linear(b/255)
const text=Y(33,19,8)
const digest=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
;(async()=>{
 const rows=[]
 for(const [id,r] of Object.entries(rooms)){
  if(r.map&&r.sourceHash!==digest('reflections/rigs/'+r.map))throw Error('HDR file changed')
  for(const [view,o] of Object.entries(r.views)){
   const src='reflections/views/'+id+'-'+view+'.webp'
   if(o.sha256!==digest(src))throw Error(src+' has changed')
   if(!['case','angle'].includes(view))continue
   const middle=view==='case'?.857:.8664,w=o.width,h=o.height
   const patch=await sharp(src).extract({left:Math.round(w*.441),width:Math.round(w*.118),top:Math.round(h*middle-w*.011),height:Math.round(w*.022)}).removeAlpha().raw().toBuffer()
   const contrasts=[]
   for(let i=0;i<patch.length;i+=3)contrasts.push((Y(patch[i],patch[i+1],patch[i+2])+.05)/(text+.05))
   contrasts.sort((a,b)=>a-b)
   const f=t=>contrasts[Math.floor(contrasts.length*t)].toFixed(2)
   rows.push({id,view,p10:f(.1),median:f(.5),p90:f(.9)})
  }
 }
 console.table(rows)
})().catch(err=>{console.error(err);process.exit(1)})
