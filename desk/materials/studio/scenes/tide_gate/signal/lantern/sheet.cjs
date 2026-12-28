'use strict';
// A single 576 px contact sheet. No interpolation or overlays on any rendered pixel.
const fs=require('node:fs');
const {join}=require('node:path');
const assert=require('node:assert/strict');
const {digest,json,sharp}=require('../globe/frames.cjs');
const file='plates/lantern-night.webp';
const record=join(__dirname,'sheet.json');
const root=join(__dirname,'..');

function cells(bevel) {
  return [
    ['Day · Kite','edge','day-base'],
    ['Day · Pale','edge','day-pale'],
    ['Day · Cobalt','edge','day-cobalt'],
    ['Dawn · '+({base:'Kite',pale:'Pale',cobalt:'Cobalt'})[bevel],'lantern','dawn-kite'],
    ['Dawn · Pin','lantern','dawn-pin'],
    ['Night · Star off','lantern','night-off-pin'],
    ['Night · Plain','lantern','night-plain'],
    ['Night · 8 mm','lantern','night-soft'],
    ['Night · 5 mm','lantern','night-pin']
  ].map(([label,group,tag],i)=>({label,source:group+'/plates/'+tag+'.webp',left:i%3*192,top:30+Math.floor(i/3)*192}));
}
async function render() {
  const tiles=cells(json(join(__dirname,'readings.json')).bevel);
  const title=tiles.map(t=>'<text x="'+(t.left+12)+'" y="'+(t.top-10)+'">'+t.label+'</text>').join('');
  const head='<svg width="576" height="576" xmlns="http://www.w3.org/2000/svg"><rect fill="#0b233b" width="576" height="576"/>'+
       '<g font-family="DejaVu Sans,Arial,sans-serif" font-size="13" fill="#fffffa" font-weight="bold">'+title+'</g></svg>';
  const images=tiles.map(({source,left,top})=>({input:join(root,source),left,top}));
  const dest=join(root,file);
  await sharp(Buffer.from(head)).composite(images).removeAlpha().webp({lossless:true}).toFile(dest);
  fs.writeFileSync(record,JSON.stringify({file,sha256:digest(dest),tiles},null,2)+'\n');
}
async function verify() {
  const r=json(record),path=join(root,r.file);
  assert.equal(file,r.file);
  assert.equal(digest(path),r.sha256);
  assert.deepEqual(r.tiles,cells(json(join(__dirname,'readings.json')).bevel));
  const {width,height,format}=await sharp(path).metadata();
  assert.deepEqual([width,height,format],[576,576,'webp']);
  for(const {source,left,top} of r.tiles) {
    const src=await sharp(join(root,source)).removeAlpha().raw().toBuffer();
    const tile=await sharp(path).extract({left,top,width:192,height:162}).removeAlpha().raw().toBuffer();
    assert(src.equals(tile),source);
  }
  console.log('Verified nine unscaled windows in the lantern comparison.');
}
module.exports={verify};
if(require.main===module) (async()=>{
  if(process.argv.includes('--archive')) await render();
  await verify();
})().catch(e=>{console.error(e);process.exitCode=1;});
