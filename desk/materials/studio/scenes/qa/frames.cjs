'use strict';
// Recheck the offline evidence without starting Blender. Add --native to
// compare this set against the complete .work PNGs and their build records.
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const M=require('../model.js');
const {sample}=require('../trial/sample.cjs');
const dir=path.resolve(__dirname,'../frames');
const read=f=>fs.readFileSync(f);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const digest=x=>hash(JSON.stringify(x,null,2)+'\n');
async function run(){
  const index=JSON.parse(read(path.join(dir,'index.json')));
  const samples=require('../frames/samples.js');
  const native=process.argv.includes('--native');
  if(native)assert.equal(require('../trial/render.cjs').fingerprint(),index.sourceSHA256);
  const fixed=index.fixed;
  assert.equal(index.scene,M.room.id);
  assert.equal(index.version,'nocturne.room-frames@1');
  assert.equal(index.width,1664);
  assert.equal(index.height,936);
  assert.equal(index.samples,28);
  assert.equal(fixed.exposureEV,M.room.camera.exposureEV);
  assert.equal(fixed.seed,M.room.seed);
  assert.deepEqual(fixed.eyeMm,M.room.camera.eyeMm);
  assert.equal(fixed.transform,'AgX');
  assert.equal(fixed.pieces,1844);
  assert.equal(fixed.vertices,276516);
  assert.match(fixed.geometrySHA256,/^[a-f0-9]{64}$/);
  assert.deepEqual(Object.keys(fixed.contacts).sort(),
    ['Lamp foot','Left board','Magnifying glass','Right board','Saucer foot','Spun foot']);
  const supports=Object.values(fixed.contacts);
  assert(supports.every(c=>c.points>0&&c.maxAbsGapMm>=0&&c.maxAbsGapMm<.005));
  assert.equal(supports.reduce((sum,c)=>sum+c.points,0),508);
  assert(fixed.lampSaucerClearanceMm>22);
  assert.equal(samples.width,index.width);
  assert.equal(samples.height,index.height);
  assert.deepEqual(samples.patches.map(p=>p.name),['Window','Star glass','Brass','Walnut','Atlas']);
  const ids=new Set(),webps=new Set(),raws=new Set();
  for(const entry of M.entries){
    const time=entry.time;
    const auto=M.resolve(M.create(time));
    for(const power of ['off','on']){
      const {frame}=M.resolve(M.create(time,power));
      const data=index.frames[frame];
      assert(data,'Missing '+frame);
      assert.deepEqual(data.document,M.create(time,frame===auto.frame?'auto':power));
      const resolved=M.resolve(data.document);
      assert.equal(resolved.frame,frame);
      assert.equal(digest(resolved.rig),data.rigSHA256);
      const bytes=read(path.join(dir,frame+'.webp'));
      assert.equal(hash(bytes),data.webpSHA256);
      const meta=await sharp(bytes).metadata();
      assert.equal(meta.format,'webp');
      assert.equal(meta.width,index.width);
      assert.equal(meta.height,index.height);
      assert(!meta.exif&&!meta.xmp&&!meta.iptc);
      assert.deepEqual(await sample(bytes),samples.values[frame]);
      if(native){
        const src=path.resolve(__dirname,'../../.work/star-glass/bake/final',frame);
        const report=JSON.parse(read(src+'.json'));
        assert.equal(report.sourceSHA256,index.sourceSHA256);
        assert.equal(report.renderer,index.renderer);
        assert.equal(report.frame,frame);
        assert.equal(report.profile,'final');
        assert.equal(report.samples,index.samples);
        assert.deepEqual(report.rig,resolved.rig);
        assert.deepEqual(report.document,data.document);
        assert.deepEqual(report.room,M.room);
        assert.deepEqual(report.fixed,index.fixed);
        const png=read(src+'.png');
        assert.equal(hash(png),report.pngSHA256);
        assert.equal(hash(await sharp(png).removeAlpha().raw().toBuffer()),data.rgbSHA256);
        assert.equal(data.rgbSHA256,report.rgbSHA256);
      }
      ids.add(frame);
      webps.add(data.webpSHA256);raws.add(data.rgbSHA256);
    }
  }
  assert.equal(ids.size,36);assert.equal(webps.size,36);assert.equal(raws.size,36);
  assert.deepEqual(new Set(Object.keys(index.frames)),ids);
  assert.deepEqual(new Set(Object.keys(samples.values)),ids);
  assert.deepEqual(new Set(fs.readdirSync(dir).filter(n=>n.endsWith('.webp')).map(n=>n.slice(0,-5))),ids);
  const pairs=M.entries.map(({time})=>{
    const stem=time.replace(':','');
    const off=samples.values[stem+'-off'],on=samples.values[stem+'-on'];
    const windowChange=Math.abs(on[0]-off[0]),paperGain=on[4]-off[4];
    assert(windowChange<.25,'Unexpected window change at '+time);
    assert(paperGain>1,'Expected a visible increase on the paper at '+time);
    return {windowChange,paperGain};
  });
  const dark=samples.values['0000-off'],readable=samples.values['0000-on'];
  const first=samples.values['0615-off'],extra=samples.values['0615-on'];
  assert(readable[4]>dark[4]*2,'Weak light on the atlas at midnight');
  assert(Math.abs(readable[0]-dark[0])<.1,'The night sky changed when switching on the reading lamp');
  assert(extra[4]>first[4]&&extra[4]-first[4]<readable[4]-dark[4],
    'The same lamp should have less effect on the page in daylight');
  assert(Math.abs(extra[0]-first[0])<.1,'The dawn sky changed when switching on the reading lamp');
  // The patch is upper blue sky. First light outshines noon as the sun moves
  // past the opening. Check the actual arc and the measured control values.
  const noon=samples.values['1200-off'][0];
  assert(Math.abs(dark[0]-1.6794)<.02 && Math.abs(noon-13.3858)<.02,
    'The midnight or noon control window has drifted');
  for (const power of ['off','on']) {
    const windowAt=t=>samples.values[t+'-'+power][0];
    for (const series of [['0000','0430','0515','0545','0615'],['2230','2100','2015','1945','1915','1830','1745','1200']]) {
      for (let i=1;i<series.length;i++)
        assert(windowAt(series[i])>windowAt(series[i-1]),'Unexpected window brightness at '+series[i]);
    }
    assert(windowAt('0615')>windowAt('1200') && windowAt('1200')>windowAt('1945'));
  }
  console.log('Verified 36 distinct '+(native?'native PNGs and ':'')+'WebPs, all light rigs, 180 readings and 508 ground contacts.');
  console.log('Midnight lamp off → on. Linear sRGB relative luminance, 0 to 100.');
  console.table(samples.patches.map(({name},i)=>({patch:name,off:dark[i],on:readable[i]})));
  console.log('Atlas at first light, lamp off → on',first[4],extra[4]);
  console.log('Across all 18 pairs, largest window change',Math.max(...pairs.map(r=>r.windowChange)).toFixed(4),
    'and smallest gain on paper',Math.min(...pairs.map(r=>r.paperGain)).toFixed(4));
}
run().catch(e=>{console.error(e);process.exitCode=1;});
