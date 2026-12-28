// From studio/ run node catalog/build.cjs after rendering the maps. No network.
const fs=require('node:fs/promises'), sharp=require('../../../../tools/browser.cjs').dependency('sharp'), path=require('node:path'),crypto=require('node:crypto')
const p='catalog/library/'
const stocks=[
 ['worked','rub-color','rub-data'],
 ['table','timber','timber-maps'],['patina','metal','metal-maps'],['cast','brass/color','brass/response'],['cut','veneer/color','veneer/response'],
 ['book','grain-maple','grain-maple-maps'],['burl','grain-burl','grain-burl-maps'],['plain','grain-joiner','grain-joiner-maps'],['skin','leather','leatherwork']
]
async function save(id,col,resp){
 const tex=k=>sharp('.work/'+k+'.png').resize({width:1800,withoutEnlargement:true})
 await tex(col).webp({quality:96,effort:5,smartSubsample:true}).toFile(p+id+'-color.webp')
 await tex(resp).png().toFile(p+id+'-channels.png')
}
async function index(){
 const list=require('./entries.js'),reviews=require('./reviews.js'),reviewed=require('./reviewed.json'),hashes={},data=[]
 if(new Set(list.map(r=>r.id)).size!==list.length||Object.keys(reviews).length!==list.length)throw Error('Check record count and unique IDs')
 await fs.mkdir('catalog/thumbs',{recursive:true})
 for(const row of list){
  const files=[]
  for(const [label,file] of Object.entries(row.maps)){
    const target=path.resolve('catalog',file),buf=await fs.readFile(target),m=await sharp(buf).metadata()
    const sha256=crypto.createHash('sha256').update(buf).digest('hex')
    const map={label,file,width:m.width,height:m.height,bytes:buf.length,sha256}
    if(reviewed[file]!==sha256){
      map.unreviewedAtIndex=true
      console.warn('Visual recheck needed for '+file)
    }
    files.push(map)
    hashes[file]=sha256
  }
  const photo=sharp(path.resolve('catalog',files[0].file))
  if(row.id==='book')photo.extract({left:140,top:842,width:334,height:182})
  if(row.license==='Project recipe'&&files.some(f=>f.width!==files[0].width||f.height!==files[0].height))throw Error('Channel dimensions differ on '+row.id)
  await photo.resize(640,350,{fit:'cover',position:row.position||'centre'}).webp({quality:90}).toFile('catalog/thumbs/'+row.id+'.webp')
  const review=reviews[row.id]
  if(!review?.reason||!review.status)throw Error('Missing visual review on '+row.id)
  const [id,label]=review.compare.split(':')
  const check=list.find(o=>o.id===id)
  if(!check||id===row.id||!['Photograph','Photogrammetry','Museum photograph'].includes(check.technique))throw Error('Missing photographic control for '+row.id)
  const file=label?check.maps[label]:Object.values(check.maps)[0]
  if(!file||files.some(f=>f.file===file))throw Error('Invalid comparison '+row.id)
  if(!row.license||!row.url||!row.source||row.inputs?.some(k=>!list.find(o=>o.id===k)))throw Error('Missing source for '+row.id)
  data.push({...row,maps:files,review:{...review,reference:id,file}})
 }
 await fs.writeFile('catalog/manifest.json',JSON.stringify(data,null,2))
 await fs.writeFile('catalog/inventory.js','window.catalog='+JSON.stringify(data)+';\n')
 console.log(data.length+' entries, '+Object.keys(hashes).length+' unique maps')
}
;(async()=>{
 if(!process.argv.includes('--index'))for(const row of stocks)await save(...row)
 await index()
})().catch(err=>{console.error(err);process.exit(1)})
