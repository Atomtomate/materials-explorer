'use strict';
// Verify the digest before reopening a locally generated file. The optional
// second render is separate from reconstructing a room from its JSON report.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {zstdDecompressSync}=require('node:zlib');
const {spawnSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const M=require('../model.js');
const {fingerprint}=require('../trial/render.cjs');
const root=path.resolve(__dirname,'../..');
const local=path.join(root,'.work/star-glass');
const read=f=>fs.readFileSync(f);
const hash=data=>createHash('sha256').update(data).digest('hex');
const rgb=f=>sharp(f).removeAlpha().raw().toBuffer();
const draft=process.argv.includes('--draft'), playback=process.argv.includes('--render');

const chamber=process.argv.includes('--chamber');
const pos=process.argv.indexOf(chamber?'--chamber':'--atelier');
const study=pos<0?null:require(chamber?'../chamber/stage.cjs':'../trial/stage.cjs').get(process.argv[pos+1]);
assert(!(draft&&study),'Only the full-sized studio frames have packed masters.');
const base=study?study.dir:local;
async function verify(id){
  const prefix=path.join(base,study?'final':draft?'studies/draft':'replay/final',id);
  const input=prefix+'.blend', rawReport=JSON.parse(read(prefix+'.json'));
  const report=study?{...rawReport.plan,...rawReport.pass,blendSHA256:rawReport.blendSHA256}:rawReport;
  if(study){
    assert.equal(report.version,chamber?'nocturne.observatory@1':'nocturne.room-print@1');
    assert.equal(report.stageSHA256,study.record.stageSHA256);
    assert.deepEqual(report.fixed,study.record.fixed);
    assert.equal(report.sourceSHA256,study.record.inputs);
    assert.deepEqual(rawReport.plan.rig,M.resolve(report.document).rig);
    assert.equal(hash(read(prefix+'.png')),rawReport.pngSHA256);
  }else{
    assert.equal(report.sourceSHA256,fingerprint());
    assert.deepEqual(report.rig,M.resolve(report.document).rig);
    if(!draft)assert.equal(report.pixelMatch,true,'Reconstructed pixels differ from the original render');
  }
  assert.equal(report.frame,id);
  const bytes=read(input);
  assert.equal(hash(bytes),report.blendSHA256);
  const raw=zstdDecompressSync(bytes);
  assert.equal(raw.toString('ascii',0,7),'BLENDER');
  assert(!/[\\/](?:Users|home|AppData|\.work)[\\/]/i.test(raw.toString('latin1')),'Local path in a packed file');
  const out=path.join(base,'reopened',report.profile);
  fs.mkdirSync(out,{recursive:true});
  const output=playback?path.join(out,id+'.png'):null;
  const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const env={...process.env,PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',
    PYTHONPATH:[root,path.join(root,'.work/blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    TEMP:base,TMP:base,BLENDER_USER_RESOURCES:path.join(base,'user')};
  const r=spawnSync(python,['-B','-u','-m','scenes.qa.reopen'],{
    env,cwd:root,input:JSON.stringify({input,output}),encoding:'utf8',windowsHide:true,maxBuffer:4*1024*1024
  });
  assert.equal(r.status,0,r.error?.message||r.stdout.slice(-600)+r.stderr.slice(-800));
  assert(r.stdout.includes('PACKED '+id));
  const result={frame:id,renderer:report.renderer,packed:report.packed,
    backend:report.backend||'CPU',device:report.device||report.adapter||'CPU',
    blendSHA256:report.blendSHA256,geometrySHA256:report.fixed.geometrySHA256,sourceSHA256:report.sourceSHA256};
  if(output){
    const original=await rgb(prefix+'.png'),after=await rgb(output);
    if(!study)assert.equal(hash(original),report.rgbSHA256);
    assert.equal(after.length,original.length);
    result.rgbSHA256=hash(after);
    let sum=0,maximum=0;
    for(let i=0;i<original.length;i++){
      const difference=Math.abs(after[i]-original[i]);
      sum+=difference;
      maximum=Math.max(maximum,difference);
    }
    result.maximumChannelError=maximum;
    result.meanChannelError=sum/after.length;
    result.originalRGBSHA256=hash(original);
    result.pixelMatch=result.rgbSHA256===result.originalRGBSHA256;
    // Saving and reading Blender's float buffers can round the final output
    // at a quantization boundary. Keep exact identity separate from tolerance.
    result.withinTolerance=maximum<=1&&result.meanChannelError<=.001;
    fs.writeFileSync(path.join(out,id+'.json'),JSON.stringify(result,null,2)+'\n');
    assert(result.withinTolerance,'Reopened image exceeds tolerance: '+JSON.stringify(result));
  }
  console.log(id,report.packed.length,'packed maps, fixed camera and geometry, no local paths',
    output?{pixelMatch:result.pixelMatch,max:result.maximumChannelError,mean:result.meanChannelError}:'.');
}
(async()=>{
  for(const id of draft?['0615-off']:['0615-off','0000-on'])await verify(id);
})().catch(err=>{console.error(err.message);process.exitCode=1;});
