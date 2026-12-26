// Run from studio/. Compare the offline registry with the maps as reviewed.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const sharp=require('../../../../tools/browser.cjs').dependency('sharp')
const reviews=require('./reviews'),entries=require('./entries'),all=require('./manifest.json')
const file=p=>path.resolve(__dirname,p)
async function audit(){
 const registry={};Function('window',fs.readFileSync(file('inventory.js'),'utf8'))(registry)
 assert.deepEqual(registry.catalog,all,'Re-index the offline inventory')
 assert.equal(entries.length,all.length)
 const fingerprints=new Set(),locked=require('./reviewed.json')
 const tally={}
 for(const r of all){
  const origin=entries.find(e=>e.id===r.id)
  const {review,maps,...meta}=r
  assert.deepEqual({...meta,maps:Object.fromEntries(maps.map(m=>[m.label,m.file]))},origin,'Source registry changed on '+r.id)
  for(const [k,v] of Object.entries(reviews[r.id]))assert.equal(review[k],v)
  const ref=all.find(e=>e.id===review.reference)
  assert.ok(ref&&ref!==r&&ref.maps.find(m=>m.file===review.file)&&ref.license==='CC0','Photo missing for '+r.id)
  const thumb=await sharp(file('thumbs/'+r.id+'.webp')).metadata()
  assert.equal(thumb.width,640)
  assert.ok(['Candidate','Trial','Rejected','Reference','Detail only'].includes(review.status))
  tally[review.status]=(tally[review.status]||0)+1
  if(!r.url.startsWith('https://'))assert.ok(fs.existsSync(file(r.url)),r.url)
  assert.ok(r.source && r.license && r.note && review.reason)
  for(const f of maps){
   const buffer=fs.readFileSync(file(f.file))
   const hash=crypto.createHash('sha256').update(buffer).digest('hex')
   assert.equal(buffer.length,f.bytes)
   assert.equal(hash,f.sha256,'Changed map '+f.file)
   assert.equal(hash,locked[f.file],'Visual recheck needed for '+f.file)
   assert.ok(!fingerprints.has(hash),'Duplicate '+f.file)
   fingerprints.add(hash)
   const {width,height}=await sharp(buffer).metadata()
   assert.deepEqual([width,height],[f.width,f.height])
   if(!['Museum photograph','AI-generated'].includes(r.technique))assert.deepEqual([width,height],[maps[0].width,maps[0].height])
  }
 }
 assert.equal(fingerprints.size,Object.keys(locked).length)
 console.log(all.length+' assessments, '+fingerprints.size+' unique files. SHA-256, registry, dimensions, photo comparisons and source paths agree.',tally)
}
audit().catch(err=>{console.error(err);process.exit(1)})
