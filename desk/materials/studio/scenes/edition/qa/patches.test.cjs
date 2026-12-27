'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {windowPixels,differences,inspect}=require('./patches.cjs');
const hash=data=>crypto.createHash('sha256').update(data).digest('hex');
const sizes=[12,28,112],width=416,height=384;

test('sloping strips follow the surface and stay inside the diagnostic window',()=>{
  assert.deepEqual(windowPixels([20,12,3,1,-1],[20,10]),[2*width*3,(width+1)*3,6]);
  assert.throws(()=>windowPixels([20,10,2,1,-1],[20,10]),{code:'ERR_ASSERTION'});
  assert.throws(()=>windowPixels([40,20,width,2,.1],[20,10]),{code:'ERR_ASSERTION'});
  const black=Buffer.alloc(60),light=Buffer.alloc(60);
  light[0]=255;
  assert.deepEqual(differences(black,light,[0,3]),{mean:42.5,p95:85});
  assert.deepEqual(differences(black,light,[3]),{mean:0,p95:0});
});

test('all four historical measurements reproduce directly from the six printed patches',async()=>{
  const dir=path.resolve(__dirname,'../../inventory/proofs');
  const data=JSON.parse(fs.readFileSync(path.join(dir,'ray-samples.json'),'utf8'));
  const bytes=fs.readFileSync(path.join(dir,'ray-samples.webp'));
  assert.equal(hash(bytes),data.sha256);
  assert.deepEqual(data.sizes,sizes);
  const early=require('../../inventory/proofs/early.json');
  assert.equal(data.sourceSHA256,early.sourceSHA256);
  const full=Array.from({length:width*height},(_,i)=>i*3);
  for(const [row,id] of ['star-glass','reading-lamp'].entries()){
    const report=data.results[id],strips=data.areas[id];
    const [left,top]=report.patch;
    const filename=Object.keys(early.images).find(f=>early.images[f].subject===id&&early.images[f].factor===18);
    const control=await sharp(path.join(dir,filename)).extract({left,top,width,height}).raw().toBuffer();
    const images=await Promise.all(sizes.map((_,col)=>sharp(bytes)
      .extract({left:col*(width+5),top:row*(height+5),width,height}).raw().toBuffer()));
    assert.deepEqual(differences(control,images[0],full),report.alignment);
    for(const key of ['blue','metal','all']){
      const mask=key==='all'?full:windowPixels(strips[key],report.patch);
      assert.deepEqual(differences(images[0],images[2],mask),report[key].from12);
      assert.deepEqual(differences(images[1],images[2],mask),report[key].from28);
    }
  }
});

test('reject mixed batches and unrelated raw passes before preparing the contact sheet',async t=>{
  const dir=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'nocturne-light-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const sourceSHA256=hash('simulated-current-build');
  const bytes=await sharp({create:{width:width+4,height:height+4,channels:3,background:'#345678'}}).png().toBuffer();
  const base={frame:'0615-off',sourceSHA256,geometrySHA256:hash('room'),renderer:'test',
    hashes:{'noisy.exr':hash('raw'),'denoised.exr':hash('processed'),'image.png':hash(bytes)},
    profile:{seed:23},padding:2,patch:[0,0,width,height]};
  for(const subject of ['star-glass','reading-lamp']){
    for(const samples of sizes){
      const f=path.join(dir,subject,String(samples));
      fs.mkdirSync(f,{recursive:true});
      const report={...base,subject,profile:{...base.profile,samples}};
      fs.writeFileSync(path.join(f,'report.json'),JSON.stringify(report));
      fs.writeFileSync(path.join(f,'image.png'),bytes);
      fs.writeFileSync(path.join(f,'noisy.exr'),'raw');
      fs.writeFileSync(path.join(f,'denoised.exr'),'processed');
    }
  }
  const record=path.join(dir,'star-glass','28','report.json');
  const report=JSON.parse(fs.readFileSync(record));
  for(const swap of [{subject:'reading-lamp'},{sourceSHA256:hash('other')},{geometrySHA256:hash('other')},
    {profile:{seed:23,samples:12}},{profile:{seed:3,samples:28}},{frame:'0000-on'}]){
    fs.writeFileSync(record,JSON.stringify({...report,...swap}));
    await assert.rejects(inspect(dir,sourceSHA256),{code:'ERR_ASSERTION'});
  }
  fs.writeFileSync(record,JSON.stringify(report));
  fs.writeFileSync(path.join(dir,'reading-lamp','12','noisy.exr'),'other pass');
  await assert.rejects(inspect(dir,sourceSHA256),{code:'ERR_ASSERTION'});
  assert(!fs.existsSync(path.join(dir,'ray-samples.webp')));
});
