'use strict';
// From Studio run node scenes/tide_gate/synthesis/indoor.cjs
// Add --native on the original workstation to remeasure the lamp's PNGs.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./groups.cjs');
const studio=path.resolve(__dirname,'../../..');
const base=path.join(studio,'scenes/studies');
const sharp=require('node:module').createRequire(path.join(studio,'composer/package.json'))('sharp');
const clock='star_glass/examples/orrery',lamp='reading_lamp/examples/reflector';
function readObject(name){
  const text=fs.readFileSync(path.join(base,clock,name),'utf8');
  return JSON.parse(text.slice(text.indexOf('{'),text.lastIndexOf('}')+1));
}
function median(values){
  const s=values.sort((a,b)=>a-b);
  return s[(s.length-1)>>1];
}
async function bead(){
  const sites=readObject('ray-data.js'),book=readObject('diagnostics.js');
  const results={};
  for(const name of ['held-0615-off-fan','almanac-0615-off-fan']){
    const entry=book[name],file=path.join(base,clock,entry.file);
    assert.equal(digest(file),entry.sha256);
    assert.equal(entry.samples,28);assert.equal(entry.factor,18);
    const {data,info}=await sharp(file).removeAlpha().raw().toBuffer({resolveWithObject:true});
    assert.deepEqual([info.width,info.height,info.channels],[1080,936,3]);
    const spots={};
    for(const [key,site] of Object.entries(sites)){
      const sample=entry.choices[key];
      assert.deepEqual(site.pixel,sample.location.slice(0,2));
      const [x,y]=site.pixel;
      const rgb=[];
      for(let j=y-2;j<=y+2;j++)for(let i=x-2;i<=x+2;i++){
        const k=3*(i+j*1080);
        rgb.push(.2126*data[k]+.7152*data[k+1]+.0722*data[k+2]);
      }
      const saved=Number(median(rgb).toFixed(2));
      assert(Math.abs(saved-sample.luma)<5);
      spots[key]={x,y,recorded:sample.luma,saved};
    }
    results[name]={file:clock+'/'+entry.file,hash:entry.sha256,spots};
  }
  return results;
}
async function cover(native){
  assert.equal(path.resolve(process.cwd()).toLowerCase(),studio.toLowerCase(),'Start in Studio for the lamp reader');
  const brass=require(path.join(base,lamp,'brass.cjs')),limb=require(path.join(base,lamp,'limb.cjs'));
  const results={};
  for(const version of ['broadgold','pearl','pearlwipe']){
    const name='dawn-part-'+version;
    const saved=brass.resolve(name,true),file=path.relative(base,saved).split(path.sep).join('/');
    const row=results[version]={file,hash:digest(saved),saved:{}};
    for(const kind of native?['saved','png']:['saved']){
      const original=brass.resolve(name,kind==='saved');
      if(kind==='png'){
        const rec=JSON.parse(fs.readFileSync(original.slice(0,-4)+'.json','utf8'));
        row.pngHash=digest(original);assert.equal(row.pngHash,rec.pngSHA256);
        assert.deepEqual(rec.rect,[1336,266,268,190]);assert.equal(rec.angle,0);
        row.png={};
      }
      for(const width of [0,894,390])row[kind][width||1608]=limb.inspect(await brass.image(original,width));
    }
  }
  return results;
}
async function inspect(native=false){
  return {bead:await bead(),cover:await cover(native)};
}
if(require.main===module)inspect(process.argv.includes('--native')).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={inspect};
