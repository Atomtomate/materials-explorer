// Lossless study crops, from the public-domain originals documented in other-checks.md and realbrass.md.
const fs=require('node:fs/promises'), sharp=require('../../../../tools/browser.cjs').dependency('sharp')
const crops=[
 ['hinge',681546,365,520],['morocco',681546,1215,1020],['loops',681149,316,230],['fine',681149,2030,1310],
 ['flange',26429,360,2640],['bluing',26429,1060,2950],['damascene',26429,1050,840],
 ['gilding',452730,32,280],['steel-edge',26522,940,987]
]
;(async()=>{
 for(const [name,id,left,top] of crops){
  const prefix='.work/otherchecks/met-'+id
  if(!JSON.parse(await fs.readFile(prefix+'.json')).isPublicDomain)throw Error('Missing CC0 record for '+id)
  const target='catalog/library/'+name+'.png'
  const im=sharp(prefix+'.jpg').extract({left,top,width:420,height:420})
  await im.clone().png().toFile(target)
  if(!(await im.raw().toBuffer()).equals(await sharp(target).raw().toBuffer()))throw Error(name)
 }
 for(const name of ['knocker','satin','lid','cup','patina','body','fitting'])await fs.copyFile('.work/realbrass/'+name+'.png','catalog/library/'+name+'.png')
 await fs.copyFile('.work/otherwood/drawer.png','catalog/library/highboy.png')
 for(const name of ['front','back'])await fs.copyFile('.work/realwalnut/'+name+'.png','catalog/library/'+name+'.png')
 for(const name of ['copper','gold'])await fs.copyFile('.work/otherchecks/'+name+'.png','catalog/library/'+name+'.png')
})().catch(err=>{console.error(err);process.exit(1)})
